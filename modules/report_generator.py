from io import BytesIO
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from database import query_one, query_all
from utils.security import can_access_incident


def generate_incident_pdf(incident_id: int, user: dict) -> bytes:
    incident = query_one("""SELECT i.*,u.name reporter,u.email reporter_email FROM incidents i
                            JOIN users u ON u.id=i.reported_by WHERE i.id=?""", (incident_id,))
    if not can_access_incident(user, incident):
        raise PermissionError("Not authorized to generate this report.")
    evidence = query_all("SELECT * FROM evidence WHERE incident_id=? ORDER BY uploaded_at", (incident_id,))
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=42,
                            title=f"Incident INC-{incident_id:05d}")
    styles = getSampleStyleSheet()
    title = ParagraphStyle("CyberTitle", parent=styles["Title"], textColor=colors.HexColor("#0B4F6C"), alignment=TA_CENTER, spaceAfter=16)
    h = ParagraphStyle("H", parent=styles["Heading2"], textColor=colors.HexColor("#087E8B"), spaceBefore=10, spaceAfter=6)
    body = styles["BodyText"]; body.leading = 15
    story = [Paragraph("Cyber Incident Management & Digital Forensics Portal", title),
             Paragraph("Official Incident Report", styles["Heading1"]), Spacer(1,8)]
    data = [
        ["Incident ID", f"INC-{incident['id']:05d}"], ["Title", incident["title"]], ["Type", incident["incident_type"]],
        ["Incident Date", incident["incident_date"]], ["Affected System", incident["affected_system"]],
        ["Risk", f"{incident['risk_score']}/25 ({incident['severity']})"], ["Status", incident["status"]],
        ["Reporter", f"{incident['reporter']} ({incident['reporter_email']})"]]
    table = Table([[Paragraph(str(a), body), Paragraph(str(b), body)] for a,b in data], colWidths=[120, 390])
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(0,-1),colors.HexColor("#E8F4F8")),("GRID",(0,0),(-1,-1),.5,colors.grey),
                               ("VALIGN",(0,0),(-1,-1),"TOP"),("PADDING",(0,0),(-1,-1),7)]))
    story += [table, Paragraph("Incident Description", h), Paragraph(incident["description"].replace("\n","<br/>"), body),
              Paragraph("Resolution Notes", h), Paragraph((incident["resolution_notes"] or "No resolution notes recorded.").replace("\n","<br/>"), body),
              Paragraph("Digital Evidence", h)]
    if evidence:
        ev_rows = [["Evidence ID","Filename","Size","SHA-256"]]
        for e in evidence:
            ev_rows.append([f"EVD-{e['id']:05d}", Paragraph(e["original_filename"], body), f"{e['file_size']:,} B", Paragraph(e["sha256_hash"], body)])
        ev = Table(ev_rows, colWidths=[65,130,65,250], repeatRows=1)
        ev.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#0B4F6C")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                                ("GRID",(0,0),(-1,-1),.4,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP"),("FONTSIZE",(0,0),(-1,-1),7),
                                ("PADDING",(0,0),(-1,-1),5)]))
        story.append(ev)
    else:
        story.append(Paragraph("No evidence is attached to this incident.", body))
    story += [Spacer(1,16), Paragraph(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Italic"])]
    doc.build(story)
    return buffer.getvalue()
