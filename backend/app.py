import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.database import Base, engine
from backend.routes import auth, job, upload, screen, candidate, reports

# Create DB tables if not present
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI-Powered Resume Screening & Candidate Ranking System",
    description="Automated PDF/DOCX Resume Parsing, Skill Extraction, SentenceTransformers Semantic Matching, Candidate Scoring & Ranking API",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router)
app.include_router(job.router)
app.include_router(upload.router)
app.include_router(screen.router)
app.include_router(candidate.router)
app.include_router(reports.router)

# Mount Static Files for Uploads and Frontend
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOADS_DIR = os.path.join(ROOT_DIR, "uploads")
FRONTEND_DIR = os.path.join(ROOT_DIR, "frontend")

os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(FRONTEND_DIR, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")
app.mount("/frontend", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

@app.on_event("startup")
def startup_event():
    try:
        from seed_data import seed_database
        seed_database()
    except Exception as e:
        print(f"Startup database seed notice: {e}")

from fastapi.responses import RedirectResponse

@app.get("/")
def read_root():
    return RedirectResponse(url="/frontend/index.html")

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "AI Resume Screening API Server is Running"}
