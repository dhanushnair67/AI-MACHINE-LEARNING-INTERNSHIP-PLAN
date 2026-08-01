import os
import shutil
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.database import get_db
from backend.models import Candidate, Skill
from backend.services.resume_parser import parse_resume_file
from backend.services.info_extractor import extract_candidate_info
from backend.services.skill_extractor import extract_skills
from backend.services.experience import extract_experience

router = APIRouter(prefix="/api/upload", tags=["Upload"])

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "uploads", "resumes")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("")
async def upload_resumes(
    files: List[UploadFile] = File(...),
    job_id: Optional[int] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Accepts single or multiple PDF/DOCX resume file uploads.
    Saves to disk, parses text, extracts skills & experience, and creates Candidate records.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded.")

    uploaded_candidates = []

    for file in files:
        filename = file.filename
        ext = os.path.splitext(filename)[1].lower()
        if ext not in [".pdf", ".docx", ".doc", ".txt"]:
            continue # Skip unsupported formats

        # Save to disk with safe filename
        safe_filename = f"{os.path.splitext(filename)[0]}_{int(os.urandom(4).hex(), 16)}{ext}"
        saved_path = os.path.join(UPLOAD_DIR, safe_filename)

        with open(saved_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 1. Parse text from file
        parsed_text = parse_resume_file(saved_path)

        # 2. Extract Candidate Info (Name, Email, Phone, Edu, URLs)
        info = extract_candidate_info(parsed_text)

        # 3. Extract Experience Years
        exp_years = extract_experience(parsed_text)

        # 4. Extract Technical Skills
        skills_found = extract_skills(parsed_text)

        # 5. Create Candidate Record in DB
        candidate = Candidate(
            name=info.get("name") or filename,
            email=info.get("email"),
            phone=info.get("phone"),
            experience_years=exp_years,
            education=info.get("education"),
            projects=info.get("projects"),
            certifications=info.get("certifications"),
            resume_path=saved_path,
            github=info.get("github"),
            linkedin=info.get("linkedin"),
            status="Pending"
        )
        db.add(candidate)
        db.commit()
        db.refresh(candidate)

        # Insert extracted skills
        for sk in skills_found:
            db_skill = Skill(candidate_id=candidate.id, skill_name=sk)
            db.add(db_skill)
        db.commit()

        uploaded_candidates.append({
            "id": candidate.id,
            "name": candidate.name,
            "filename": filename,
            "skills": skills_found,
            "experience_years": exp_years
        })

    return {
        "message": f"Successfully uploaded and parsed {len(uploaded_candidates)} resumes.",
        "candidates": uploaded_candidates
    }
