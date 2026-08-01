from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.database import get_db
from backend.models import Candidate, Skill, Screening
from backend.schemas import CandidateResponse

router = APIRouter(prefix="/api/candidates", tags=["Candidates"])

@router.get("", response_model=List[CandidateResponse])
def list_candidates(
    search: Optional[str] = None,
    skill: Optional[str] = None,
    min_exp: Optional[float] = None,
    min_score: Optional[float] = None,
    status: Optional[str] = None,
    job_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """
    Retrieves candidates leaderboard with live search and multi-parameter filtering.
    """
    query = db.query(Candidate)

    if search:
        search_fmt = f"%{search}%"
        query = query.filter(
            (Candidate.name.ilike(search_fmt)) |
            (Candidate.email.ilike(search_fmt)) |
            (Candidate.education.ilike(search_fmt))
        )

    if skill:
        query = query.join(Candidate.skills).filter(Skill.skill_name.ilike(f"%{skill}%"))

    if min_exp is not None:
        query = query.filter(Candidate.experience_years >= min_exp)

    if min_score is not None:
        query = query.filter(Candidate.score >= min_score)

    if status and status != "All":
        query = query.filter(Candidate.status == status)

    if job_id:
        query = query.join(Candidate.screenings).filter(Screening.job_id == job_id)

    candidates = query.order_by(Candidate.score.desc()).all()
    return candidates

@router.get("/{candidate_id}")
def get_candidate_detail(candidate_id: int, db: Session = Depends(get_db)):
    """
    Returns full candidate profile including extracted skills, screening evaluation,
    AI recommendation, and breaking scores.
    """
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    skills_list = [sk.skill_name for sk in candidate.skills]
    
    # Get latest screening evaluation
    screening = db.query(Screening).filter(Screening.candidate_id == candidate_id).order_by(Screening.created_at.desc()).first()
    
    screening_data = None
    if screening:
        screening_data = {
            "matching_score": screening.matching_score,
            "skills_score": screening.skills_score,
            "experience_score": screening.experience_score,
            "education_score": screening.education_score,
            "projects_score": screening.projects_score,
            "certs_score": screening.certs_score,
            "final_score": screening.final_score,
            "rank": screening.rank,
            "remarks": screening.remarks,
            "recommendation": screening.recommendation,
            "job_title": screening.job.title if screening.job else "General Role"
        }

    return {
        "id": candidate.id,
        "name": candidate.name,
        "email": candidate.email,
        "phone": candidate.phone,
        "experience_years": candidate.experience_years,
        "education": candidate.education,
        "projects": candidate.projects,
        "certifications": candidate.certifications,
        "github": candidate.github,
        "linkedin": candidate.linkedin,
        "resume_path": candidate.resume_path,
        "score": candidate.score,
        "rank": candidate.rank,
        "status": candidate.status,
        "created_at": candidate.created_at,
        "skills": skills_list,
        "screening": screening_data
    }

@router.patch("/{candidate_id}/status")
def update_candidate_status(candidate_id: int, status: str = Query(...), db: Session = Depends(get_db)):
    """
    Updates candidate recruiter status (Shortlisted, Rejected, Interview, Pending).
    """
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    if status not in ["Pending", "Shortlisted", "Interview", "Rejected"]:
        raise HTTPException(status_code=400, detail="Invalid status value")

    candidate.status = status
    db.commit()
    db.refresh(candidate)

    return {"message": f"Candidate status updated to {status}", "candidate_id": candidate_id, "status": candidate.status}
