import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from backend.database import get_db
from backend.models import Candidate, Screening

router = APIRouter(prefix="/api/reports", tags=["Reports"])

REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "uploads", "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

@router.get("/{candidate_id}")
def generate_candidate_pdf_report(candidate_id: int, db: Session = Depends(get_db)):
    """
    Generates a professional PDF Candidate Evaluation Report with score breakdown,
    skills, experience, and AI Recommendation.
    """
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    screening = db.query(Screening).filter(Screening.candidate_id == candidate_id).order_by(Screening.created_at.desc()).first()

    pdf_filename = f"report_candidate_{candidate_id}.pdf"
    pdf_path = os.path.join(REPORTS_DIR, pdf_filename)

    # Build PDF using ReportLab
    doc = SimpleDocTemplate(pdf_path, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=20, textColor=colors.HexColor("#1e293b"), spaceAfter=6)
    subtitle_style = ParagraphStyle('SubTitleStyle', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor("#64748b"), spaceAfter=12)
    heading_style = ParagraphStyle('HeadingStyle', parent=styles['Heading2'], fontSize=14, textColor=colors.HexColor("#0f172a"), spaceBefore=12, spaceAfter=6)
    body_style = ParagraphStyle('BodyStyle', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor("#334155"), leading=14)
    alert_style = ParagraphStyle('AlertStyle', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor("#1e3a8a"), leading=14, backColor=colors.HexColor("#dbeafe"), borderPadding=8)

    # Header
    story.append(Paragraph("AI Resume Screening & Evaluation Report", title_style))
    story.append(Paragraph(f"Generated for Candidate ID #{candidate.id} | Date: {candidate.created_at.strftime('%Y-%m-%d')}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=15))

    # Candidate Profile Summary Table
    profile_data = [
        [Paragraph("<b>Full Name:</b>", body_style), Paragraph(candidate.name or "N/A", body_style),
         Paragraph("<b>Email:</b>", body_style), Paragraph(candidate.email or "N/A", body_style)],
        [Paragraph("<b>Phone:</b>", body_style), Paragraph(candidate.phone or "N/A", body_style),
         Paragraph("<b>Experience:</b>", body_style), Paragraph(f"{candidate.experience_years} Years", body_style)],
        [Paragraph("<b>Education:</b>", body_style), Paragraph(candidate.education or "N/A", body_style),
         Paragraph("<b>Recruiter Status:</b>", body_style), Paragraph(candidate.status, body_style)],
        [Paragraph("<b>Global Rank:</b>", body_style), Paragraph(f"#{candidate.rank}", body_style),
         Paragraph("<b>AI Total Score:</b>", body_style), Paragraph(f"<b>{candidate.score} / 100</b>", body_style)]
    ]
    t_profile = Table(profile_data, colWidths=[100, 160, 100, 160])
    t_profile.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_profile)
    story.append(Spacer(1, 15))

    # AI Recommendation Box
    rec_text = screening.recommendation if screening else "Evaluation pending screening execution."
    story.append(Paragraph("<b>AI Recommendation & Compatibility Assessment</b>", heading_style))
    story.append(Paragraph(rec_text, alert_style))
    story.append(Spacer(1, 15))

    # Score Breakdown Table
    story.append(Paragraph("<b>Detailed Score Breakdown (Weighted Formula)</b>", heading_style))
    
    match_score = screening.matching_score if screening else 0.0
    skills_score = screening.skills_score if screening else 0.0
    exp_score = screening.experience_score if screening else 0.0
    edu_score = screening.education_score if screening else 0.0
    proj_score = screening.projects_score if screening else 0.0
    cert_score = screening.certs_score if screening else 0.0
    final_score = screening.final_score if screening else candidate.score

    score_data = [
        ["Evaluation Dimension", "Weight", "Score Obtained", "Max Score"],
        ["AI Semantic Matching (SentenceTransformers)", "40% (Blended)", f"{match_score}%", "100%"],
        ["Technical Skills Matching", "40%", f"{skills_score} pts", "40 pts"],
        ["Work Experience Match", "25%", f"{exp_score} pts", "25 pts"],
        ["Educational Qualification", "15%", f"{edu_score} pts", "15 pts"],
        ["Projects & Portfolio", "10%", f"{proj_score} pts", "10 pts"],
        ["Certifications & Licenses", "10%", f"{cert_score} pts", "10 pts"],
        ["OVERALL COMBINED SCORE", "100%", f"{final_score} / 100", "100"]
    ]
    t_score = Table(score_data, colWidths=[220, 100, 100, 100])
    t_score.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0f172a")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#f1f5f9")),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_score)
    story.append(Spacer(1, 15))

    # Extracted Skills
    story.append(Paragraph("<b>Extracted Candidate Technical Skills</b>", heading_style))
    skills_list = [sk.skill_name for sk in candidate.skills]
    skills_str = ", ".join(skills_list) if skills_list else "No technical skills detected."
    story.append(Paragraph(skills_str, body_style))
    story.append(Spacer(1, 15))

    # Build PDF document
    doc.build(story)

    return FileResponse(pdf_path, media_type="application/pdf", filename=pdf_filename)
