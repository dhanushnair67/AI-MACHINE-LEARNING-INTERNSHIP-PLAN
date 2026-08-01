from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.database import get_db
from backend.models import Candidate, Job, Screening, Skill
from backend.services.resume_parser import parse_resume_file
from backend.services.matching import compute_similarity
from backend.services.ranking import calculate_candidate_score

router = APIRouter(prefix="/api/screen", tags=["Screening"])

@router.post("/{job_id}")
def screen_candidates(job_id: int, db: Session = Depends(get_db)):
    """
    Executes AI screening for all candidates against the given job_id.
    Calculates semantic similarity, weighted sub-scores, ranks candidates,
    stores results in the database, and updates candidate ranks.
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")

    job_text = f"{job.title} {job.description} {job.skills} {job.education or ''}"
    job_required_skills = [s.strip() for s in job.skills.split(",") if s.strip()]

    candidates = db.query(Candidate).all()
    if not candidates:
        return {"message": "No candidates found to screen.", "screenings": []}

    screened_results = []

    for cand in candidates:
        # Read resume text
        resume_text = parse_resume_file(cand.resume_path)

        # Candidate skills
        cand_skills = [sk.skill_name for sk in cand.skills]

        # 1. Semantic Similarity via SentenceTransformers
        semantic_sim = compute_similarity(job_text, resume_text)

        # 2. Score Calculation & AI Recommendation
        score_eval = calculate_candidate_score(
            candidate_skills=cand_skills,
            candidate_exp=cand.experience_years,
            candidate_edu=cand.education or "",
            has_projects=bool(cand.projects),
            has_certs=bool(cand.certifications),
            job_required_skills=job_required_skills,
            job_min_exp=job.min_experience,
            semantic_matching_score=semantic_sim
        )

        # Check existing screening record
        screening = db.query(Screening).filter(
            Screening.candidate_id == cand.id,
            Screening.job_id == job_id
        ).first()

        if not screening:
            screening = Screening(
                candidate_id=cand.id,
                job_id=job_id
            )
            db.add(screening)

        screening.matching_score = semantic_sim
        screening.skills_score = score_eval["skills_score"]
        screening.experience_score = score_eval["experience_score"]
        screening.education_score = score_eval["education_score"]
        screening.projects_score = score_eval["projects_score"]
        screening.certs_score = score_eval["certs_score"]
        screening.final_score = score_eval["final_score"]
        screening.remarks = score_eval["remarks"]
        screening.recommendation = score_eval["recommendation"]
        screening.status = "Evaluated"

        # Update candidate overall score
        cand.score = score_eval["final_score"]

        db.commit()
        db.refresh(screening)
        screened_results.append(screening)

    # 3. Global Ranking Calculation (Sort descending by final_score)
    all_screenings = db.query(Screening).filter(Screening.job_id == job_id).order_by(Screening.final_score.desc()).all()
    for rank_idx, scr in enumerate(all_screenings, start=1):
        scr.rank = rank_idx
        # Update candidate rank in Candidate table
        cand = db.query(Candidate).filter(Candidate.id == scr.candidate_id).first()
        if cand:
            cand.rank = rank_idx
    db.commit()

    return {
        "message": f"Screening completed for {len(screened_results)} candidates.",
        "job_title": job.title,
        "total_screened": len(screened_results)
    }
