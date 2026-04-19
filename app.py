import os
import json
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify
from dotenv import load_dotenv

load_dotenv()

from agent import RiskAssessmentAgent, generate_report
from knowledge_base import STORE_ZONES, ZONE_DESCRIPTIONS, RISK_MATRIX

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-in-production")

# In-memory audit log (replace with DB in production)
_audit_log: list[dict] = []


def _get_agent() -> RiskAssessmentAgent:
    return RiskAssessmentAgent()


def _store_info() -> dict:
    return {
        "store_name": os.getenv("STORE_NAME", "Tesco Donnybrook"),
        "store_address": os.getenv("STORE_ADDRESS", "Donnybrook, Dublin 14, Ireland"),
        "manager": os.getenv("STORE_MANAGER", "Store Manager"),
        "hs_officer": os.getenv("HS_OFFICER", "H&S Officer"),
    }


@app.route("/")
def index():
    zones = [
        {"key": k, "label": v["label"], "description": v["description"]}
        for k, v in ZONE_DESCRIPTIONS.items()
    ]
    return render_template("index.html", zones=zones, store=_store_info())


@app.route("/assess", methods=["POST"])
def assess():
    zone = request.form.get("zone", "").strip()
    report = request.form.get("report", "").strip()
    reporter_name = request.form.get("reporter_name", "Anonymous").strip()
    reporter_role = request.form.get("reporter_role", "Staff Member").strip()

    if not zone or zone not in STORE_ZONES:
        flash("Please select a valid store zone.", "error")
        return redirect(url_for("index"))

    if len(report) < 20:
        flash("Please provide a more detailed hazard observation (at least 20 characters).", "error")
        return redirect(url_for("index"))

    try:
        agent = _get_agent()
        result = agent.assess(zone, report, _store_info())

        report_path = generate_report(
            result["assessment"],
            result["ssow"],
            result["capa"],
            output_dir=os.getenv("REPORT_OUTPUT_DIR", "reports"),
        )

        entry = {
            "id": len(_audit_log) + 1,
            "timestamp": datetime.now().isoformat(),
            "zone": zone,
            "zone_label": ZONE_DESCRIPTIONS.get(zone, {}).get("label", zone),
            "reporter_name": reporter_name,
            "reporter_role": reporter_role,
            "hazard_count": len(result["assessment"].get("hazards", [])),
            "overall_risk": result["assessment"].get("overall_risk_level", "unknown"),
            "capa_count": len(result["capa"].get("actions", [])),
            "report_file": os.path.basename(report_path),
            "result": result,
        }
        _audit_log.append(entry)

        return render_template(
            "result.html",
            entry=entry,
            store=_store_info(),
            risk_colours={
                "low": "#2e7d32",
                "medium": "#f57f17",
                "high": "#e65100",
                "critical": "#b71c1c",
            },
        )

    except json.JSONDecodeError:
        flash("The AI returned an unexpected response. Please try again.", "error")
        return redirect(url_for("index"))
    except Exception as e:
        flash(f"Assessment failed: {str(e)}", "error")
        return redirect(url_for("index"))


@app.route("/triage", methods=["GET", "POST"])
def triage():
    if request.method == "GET":
        return render_template("triage.html", store=_store_info())

    description = request.form.get("description", "").strip()
    if len(description) < 10:
        flash("Please describe the hazard in more detail.", "error")
        return redirect(url_for("triage"))

    try:
        agent = _get_agent()
        result = agent.quick_triage(description)
        return render_template(
            "triage_result.html",
            result=result,
            store=_store_info(),
            risk_colours={
                "low": "#2e7d32",
                "medium": "#f57f17",
                "high": "#e65100",
                "critical": "#b71c1c",
            },
        )
    except Exception as e:
        flash(f"Triage failed: {str(e)}", "error")
        return redirect(url_for("triage"))


@app.route("/dashboard")
def dashboard():
    summary = {
        "total_assessments": len(_audit_log),
        "critical": sum(1 for e in _audit_log if e["overall_risk"] == "critical"),
        "high": sum(1 for e in _audit_log if e["overall_risk"] == "high"),
        "medium": sum(1 for e in _audit_log if e["overall_risk"] == "medium"),
        "low": sum(1 for e in _audit_log if e["overall_risk"] == "low"),
        "open_capas": sum(e["capa_count"] for e in _audit_log),
    }
    return render_template(
        "dashboard.html",
        audit_log=list(reversed(_audit_log)),
        summary=summary,
        store=_store_info(),
        risk_colours={
            "low": "#2e7d32",
            "medium": "#f57f17",
            "high": "#e65100",
            "critical": "#b71c1c",
        },
    )


@app.route("/report/<filename>")
def view_report(filename):
    report_dir = os.path.abspath(os.getenv("REPORT_OUTPUT_DIR", "reports"))
    filepath = os.path.join(report_dir, filename)
    if not os.path.exists(filepath):
        flash("Report not found.", "error")
        return redirect(url_for("dashboard"))
    return send_file(filepath, mimetype="text/html")


@app.route("/api/triage", methods=["POST"])
def api_triage():
    """JSON API endpoint for quick triage."""
    data = request.get_json(silent=True) or {}
    description = data.get("description", "").strip()
    if not description:
        return jsonify({"error": "description is required"}), 400
    try:
        agent = _get_agent()
        result = agent.quick_triage(description)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/assess", methods=["POST"])
def api_assess():
    """JSON API endpoint for full assessment."""
    data = request.get_json(silent=True) or {}
    zone = data.get("zone", "").strip()
    report = data.get("report", "").strip()
    if not zone or not report:
        return jsonify({"error": "zone and report are required"}), 400
    if zone not in STORE_ZONES:
        return jsonify({"error": f"Invalid zone. Valid zones: {STORE_ZONES}"}), 400
    try:
        agent = _get_agent()
        result = agent.assess(zone, report, _store_info())
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(debug=debug, host="0.0.0.0", port=5000)
