# AI-Powered Resume Screening & Candidate Ranking System

An intelligent, full-stack enterprise platform that automates PDF/DOCX resume uploading, candidate information extraction (Name, Email, Phone, Skills, Experience, Education, Projects, Certifications), semantic similarity vector matching using `SentenceTransformers` (`all-MiniLM-L6-v2`), candidate scoring, automated ranking, interactive recruiter dashboard, and PDF report generation.

---

## Architecture & Features

### 1. Resume Parsing & Information Extraction Engine
- **Multi-Format Support**: Parses `.pdf` (via `pdfplumber` & `PyPDF2`) and `.docx` (via `python-docx`).
- **Skill Extraction**: Matches against a comprehensive tech taxonomy (Python, FastAPI, React, SQL, Git, Docker, PyTorch, Kubernetes, etc.).
- **Experience Calculator**: Robust regex parsing for year/month ranges and experience strings (e.g. `3.5 Years`).
- **Contact & Edu Extractor**: Auto-detects Email, Phone, Education degrees, LinkedIn, and GitHub profiles.

### 2. AI Semantic Matching & Candidate Scoring
- **SentenceTransformers Vector Similarity**: Converts Job Descriptions and Resumes into dense vector embeddings using `all-MiniLM-L6-v2` and computes Cosine Similarity.
- **Weighted Formula Scoring (0 - 100)**:
  - Technical Skills Matching: **40%**
  - Experience Match: **25%**
  - Education Level: **15%**
  - Projects: **10%**
  - Certifications: **10%**
- **AI Recommendation**: Automatically generates evaluation summaries and candidate recommendations.

### 3. Recruiter Dashboard & Candidate Leaderboard
- **Metric Cards**: Real-time counters for Total Candidates, Today's Uploads, Top Score, and Average Score.
- **Chart.js Visualizations**: Interactive Skills Distribution and Experience Level charts.
- **Multi-Filter Leaderboard**: Live keyword search, skill filtering, experience sliders, and status management (Pending, Shortlisted, Interview, Rejected).
- **PDF Report Generator**: PDF reports generated via `ReportLab` (`/api/reports/{id}`).

---

## Quick Start Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize & Seed Database
Seed default admin credentials (`admin` / `admin123`), sample job descriptions, and test resumes:
```bash
python seed_data.py
```

### 3. Start Application Server
Run Uvicorn dev server:
```bash
python -m uvicorn backend.app:app --reload --port 8000
```

### 4. Access Web Interface
Open your browser and navigate to:
- **Web Application**: `http://localhost:8000/frontend/index.html`
- **Interactive OpenAPI Documentation**: `http://localhost:8000/docs`

---

## Default Recruiter Login Credentials
- **Username**: `admin`
- **Password**: `admin123`

---

## API Endpoints Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/auth/login` | Recruiter authentication |
| `GET` | `/api/jobs` | List posted job descriptions |
| `POST` | `/api/jobs` | Create new job description |
| `POST` | `/api/upload` | Batch upload & parse PDF/DOCX resumes |
| `POST` | `/api/screen/{job_id}` | Execute AI matching, scoring & ranking |
| `GET` | `/api/candidates` | List ranked candidates with search/filters |
| `GET` | `/api/candidates/{id}` | Detailed candidate profile & score breakdown |
| `PATCH` | `/api/candidates/{id}/status` | Update recruiter status (Shortlisted/Interview/Rejected) |
| `GET` | `/api/reports/{id}` | Download generated PDF Evaluation Report |
