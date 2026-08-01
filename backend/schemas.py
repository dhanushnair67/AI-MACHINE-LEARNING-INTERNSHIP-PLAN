from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class SkillBase(BaseModel):
    skill_name: str

class SkillCreate(SkillBase):
    pass

class SkillResponse(SkillBase):
    id: int
    candidate_id: int

    class Config:
        from_attributes = True

class JobBase(BaseModel):
    title: str
    description: str
    skills: str
    min_experience: Optional[float] = 0.0
    education: Optional[str] = "Bachelor's Degree"
    location: Optional[str] = "Remote"
    salary: Optional[str] = "Negotiable"

class JobCreate(JobBase):
    pass

class JobResponse(JobBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class CandidateBase(BaseModel):
    name: Optional[str] = "Unknown"
    email: Optional[str] = None
    phone: Optional[str] = None
    experience_years: Optional[float] = 0.0
    education: Optional[str] = None
    projects: Optional[str] = None
    certifications: Optional[str] = None
    github: Optional[str] = None
    linkedin: Optional[str] = None

class CandidateResponse(CandidateBase):
    id: int
    resume_path: str
    score: float
    rank: int
    status: str
    created_at: datetime
    skills: List[SkillResponse] = []

    class Config:
        from_attributes = True

class ScreeningResponse(BaseModel):
    id: int
    candidate_id: int
    job_id: int
    matching_score: float
    skills_score: float
    experience_score: float
    education_score: float
    projects_score: float
    certs_score: float
    final_score: float
    rank: int
    remarks: Optional[str]
    recommendation: Optional[str]
    status: str
    created_at: datetime
    candidate: Optional[CandidateResponse] = None

    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    username: str
