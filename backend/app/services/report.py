from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

def generate_pdf(data, path="report.pdf"):
    doc = SimpleDocTemplate(path)
    styles = getSampleStyleSheet()

    elements = []

    elements.append(Paragraph("Reconciliation Report", styles["Title"]))
    elements.append(Spacer(1, 12))

    for m in data.get("mismatches", []):
        text = f"Invoice: {m['invoice_id']} | Type: {m['type']} | Impact: {m.get('difference')}"
        elements.append(Paragraph(text, styles["Normal"]))
        elements.append(Spacer(1, 8))

    doc.build(elements)

    return path