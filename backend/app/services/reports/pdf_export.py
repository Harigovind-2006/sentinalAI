import io
from typing import Any, Dict

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def generate_report_pdf(report: Dict[str, Any]) -> bytes:
    """Render an investigation report dictionary into a downloadable PDF byte stream."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, title="SentinelAI Incident Report")
    styles = getSampleStyleSheet()
    story = []

    title = report.get("title") or "SentinelAI Investigation Report"
    story.append(Paragraph(f"<b>{title}</b>", styles["Title"]))
    story.append(Spacer(1, 12))

    severity = str(report.get("severity", "medium")).upper()
    confidence = report.get("confidence", 0.5)
    story.append(Paragraph(f"<b>Severity:</b> {severity} &nbsp;&nbsp; <b>Confidence:</b> {confidence}", styles["Normal"]))
    story.append(Spacer(1, 10))

    summary = report.get("executive_summary") or "No summary available."
    story.append(Paragraph("<b>Executive Summary</b>", styles["Heading2"]))
    story.append(Paragraph(summary, styles["Normal"]))
    story.append(Spacer(1, 10))

    hypothesis = report.get("attack_hypothesis")
    if hypothesis:
        story.append(Paragraph("<b>Assessment & Hypothesis</b>", styles["Heading2"]))
        story.append(Paragraph(hypothesis, styles["Normal"]))
        story.append(Spacer(1, 10))

    evidence = report.get("supporting_evidence") or []
    if evidence:
        story.append(Paragraph("<b>Supporting Evidence</b>", styles["Heading2"]))
        for item in evidence:
            story.append(Paragraph(f"&bull; {item}", styles["Normal"]))
        story.append(Spacer(1, 10))

    actions = report.get("recommended_actions") or []
    if actions:
        story.append(Paragraph("<b>Recommended Defensive Actions</b>", styles["Heading2"]))
        for act in actions:
            if isinstance(act, dict):
                line = f"[{act.get('priority', 'P2')}] {act.get('action', '')} — {act.get('rationale', '')}"
            else:
                line = str(act)
            story.append(Paragraph(f"&bull; {line}", styles["Normal"]))
        story.append(Spacer(1, 10))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
