import os
from datetime import datetime
from jinja2 import Environment, FileSystemLoader


def generate_report(assessment: dict, ssow: dict, capa: dict, output_dir: str = "reports") -> str:
    """
    Render the full risk assessment report as an HTML file.
    Returns the file path of the generated report.
    """
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zone_slug = assessment.get("zone", "store").replace("_", "-")
    filename = f"risk_assessment_{zone_slug}_{timestamp}.html"
    filepath = os.path.join(output_dir, filename)

    template_dir = os.path.join(os.path.dirname(__file__), "..", "templates")
    env = Environment(loader=FileSystemLoader(template_dir), autoescape=True)
    template = env.get_template("report.html")

    html = template.render(
        assessment=assessment,
        ssow=ssow,
        capa=capa,
        generated_at=datetime.now().strftime("%d %B %Y at %H:%M"),
        risk_colours={
            "low": "#2e7d32",
            "medium": "#f57f17",
            "high": "#e65100",
            "critical": "#b71c1c",
        },
    )

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    return filepath
