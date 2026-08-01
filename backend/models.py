from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base

class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    description = Column(Text, nullable=False)
    skills = Column(Text, nullable=False) # Comma-separated or JSON list
    min_experience = Column(Float, default=0.0)
    education = Column(String, nullable=True)
    location = Column(String, nullable=True)
    salary = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    screenings = relationship("Screening", back_populates="job", cascade="all, delete-orphan")

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=True)
    email = Column(String, index=True, nullable=True)
    phone = Column(String, nullable=True)
    experience_years = Column(Float, default=0.0)
    education = Column(String, nullable=True)
    projects = Column(Text, nullable=True)
    certifications = Column(Text, nullable=True)
    resume_path = Column(String, nullable=False)
    github = Column(String, nullable=True)
    linkedin = Column(String, nullable=True)
    score = Column(Float, default=0.0)
    rank = Column(Integer, default=0)
    status = Column(String, default="Pending") # Pending, Shortlisted, Interview, Rejected
    created_at = Column(DateTime, default=datetime.utcnow)

    skills = relationship("Skill", back_populates="candidate", cascade="all, delete-orphan")
    screenings = relationship("Screening", back_populates="candidate", cascade="all, delete-orphan")

class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    skill_name = Column(String, index=True, nullable=False)

    candidate = relationship("Candidate", back_populates="skills")

class Screening(Base):
    __tablename__ = "screenings"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    
    matching_score = Column(Float, default=0.0)   # Semantic Similarity % (0-100)
    skills_score = Column(Float, default=0.0)     # Skills score (0-40)
    experience_score = Column(Float, default=0.0) # Experience score (0-25)
    education_score = Column(Float, default=0.0)  # Education score (0-15)
    projects_score = Column(Float, default=0.0)   # Projects score (0-10)
    certs_score = Column(Float, default=0.0)      # Certifications score (0-10)
    final_score = Column(Float, default=0.0)      # Weighted Total (0-100)
    rank = Column(Integer, default=0)
    remarks = Column(Text, nullable=True)
    recommendation = Column(Text, nullable=True)
    status = Column(String, default="Evaluated")
    created_at = Column(DateTime, default=datetime.utcnow)

    candidate = relationship("Candidate", back_populates="screenings")
    job = relationship("Job", back_populates="screenings")
