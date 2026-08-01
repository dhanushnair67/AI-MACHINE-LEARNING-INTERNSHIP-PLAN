from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.database import get_db
from backend.models import Job
from backend.schemas import JobCreate, JobResponse

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])

@router.post("", response_model=JobResponse)
def create_job(job_in: JobCreate, db: Session = Depends(get_db)):
    """
    Create a new Job Description.
    """
    new_job = Job(
        title=job_in.title,
        description=job_in.description,
        skills=job_in.skills,
        min_experience=job_in.min_experience or 0.0,
        education=job_in.education,
        location=job_in.location,
        salary=job_in.salary
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job

@router.get("", response_model=List[JobResponse])
def list_jobs(db: Session = Depends(get_db)):
    """
    List all posted Job Descriptions.
    """
    jobs = db.query(Job).order_by(Job.created_at.desc()).all()
    return jobs

@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """
    Get Job Details by ID.
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
