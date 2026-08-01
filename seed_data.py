import os
from backend.database import SessionLocal, Base, engine
from backend.models import Admin, Job, Candidate, Skill, Screening
from backend.services.resume_parser import parse_resume_file
from backend.services.info_extractor import extract_candidate_info
from backend.services.skill_extractor import extract_skills
from backend.services.experience import extract_experience
from backend.services.matching import compute_similarity
from backend.services.ranking import calculate_candidate_score

# Ensure database tables exist
Base.metadata.create_all(bind=engine)

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads", "resumes")
os.makedirs(UPLOAD_DIR, exist_ok=True)

SAMPLE_RESUMES = [
    {
        "filename": "john_doe_python_dev.txt",
        "text": """
John Doe
Senior Python Developer
Email: john.doe@email.com | Phone: (555) 234-5678
LinkedIn: https://linkedin.com/in/johndoe-dev | GitHub: https://github.com/johndoe

SUMMARY
Senior Python Developer with 5 years of hands-on experience building enterprise REST APIs, microservices, and AI-driven applications. Proficient in FastAPI, Django, PostgreSQL, Docker, and Scikit-Learn.

TECHNICAL SKILLS
Languages: Python, SQL, JavaScript, HTML, CSS
Frameworks: FastAPI, Django, Flask, PyTorch, Scikit-Learn, Pandas, NumPy
Databases & Cloud: PostgreSQL, SQLite, Redis, Docker, AWS, Git, CI/CD

EXPERIENCE
Senior Software Engineer - Tech Corp (2021 - Present)
- Architected high-performance backend microservices using FastAPI and SQLAlchemy handling 2M requests/day.
- Integrated Sentence Transformers and spaCy for intelligent NLP document search.
- Deployed Docker containers on AWS EC2 with Automated CI/CD pipelines.

Python Developer - Data Systems Inc (2019 - 2021)
- Developed RESTful APIs with Django & PostgreSQL.
- Optimized database queries, reducing response times by 35%.

EDUCATION
Master of Science in Computer Science (MS CS) - State University (2019)
B.E. Computer Science & Engineering (2017)

PROJECTS & CERTIFICATIONS
- AI Resume Parser & Ranking Engine (Python, FastAPI, SpaCy)
- AWS Certified Solutions Architect - Associate
        """
    },
    {
        "filename": "rahul_sharma_fullstack.txt",
        "text": """
Rahul Sharma
Full Stack React & Node Developer
Email: rahul.sharma@techmail.com | Phone: 9876543210
LinkedIn: https://linkedin.com/in/rahul-sharma-dev | GitHub: https://github.com/rahulsharma

PROFILE
Passionate Full Stack Developer with 3.5 years of experience creating responsive web applications using React.js, Node.js, Express, MongoDB, and TailwindCSS.

SKILLS
Frontend: React, React.js, Redux, JavaScript, TypeScript, HTML, CSS, TailwindCSS, Bootstrap
Backend: Node.js, Express, Python, REST API, GraphQL
Databases & Tools: MongoDB, PostgreSQL, Git, Docker, AWS

EXPERIENCE
Full Stack Developer - Innovate Solutions (2021 - Present)
- Built interactive single-page web applications using React.js and Redux.
- Designed secure REST APIs with Node.js and MongoDB.
- Configured Git actions for continuous integration.

EDUCATION
B.Tech in Information Technology - National Institute of Technology (2020)

PROJECTS
- E-Commerce Web Application (React, Node.js, MongoDB)
- Real-Time Chat System (WebSockets, Express, React)
        """
    },
    {
        "filename": "ankit_verma_data_scientist.txt",
        "text": """
Ankit Verma
Machine Learning & Data Science Engineer
Email: ankit.verma@ai-lab.io | Phone: 9123456780
GitHub: https://github.com/ankitverma-ai

SUMMARY
Data Scientist & AI Engineer with 4 years of experience building Machine Learning models, NLP pipelines, and computer vision systems.

SKILLS
AI/ML: Python, TensorFlow, PyTorch, Scikit-Learn, SpaCy, NLTK, OpenCV, Transformers, LLMs
Data & Backend: Pandas, NumPy, SQL, FastAPI, PostgreSQL, Git, Docker, Linux

EXPERIENCE
AI Researcher & ML Engineer - Neural Analytics (2020 - Present)
- Trained BERT and Transformer models for text classification and sentiment analysis.
- Deployed machine learning models via FastAPI REST services.

EDUCATION
B.E. Computer Science - City Engineering College (2020)
        """
    },
    {
        "filename": "kiran_kumar_junior_dev.txt",
        "text": """
Kiran Kumar
Junior Web Developer
Email: kiran.kumar@gmail.com | Phone: 8765432109

SUMMARY
Enthusiastic Junior Developer with 1 year of experience in HTML, CSS, JavaScript, and basic Python.

SKILLS
Languages: HTML, CSS, JavaScript, Python, SQL
Tools: Git, VS Code

EXPERIENCE
Junior Web Developer - Web Studio (2023 - Present)
- Created landing pages using HTML5, CSS3, and JavaScript.

EDUCATION
B.Sc Computer Science (2023)
        """
    }
]

def seed_database():
    db = SessionLocal()
    try:
        print("1. Seeding Admin Account...")
        admin = db.query(Admin).filter(Admin.username == "admin").first()
        if not admin:
            admin = Admin(username="admin", password_hash="admin123")
            db.add(admin)
            db.commit()

        print("2. Seeding Sample Jobs...")
        job1 = db.query(Job).filter(Job.title == "Senior Python & FastAPI Developer").first()
        if not job1:
            job1 = Job(
                title="Senior Python & FastAPI Developer",
                description="We are looking for a Senior Python Developer with strong expertise in FastAPI, PostgreSQL, Docker, REST APIs, and Machine Learning / NLP capabilities.",
                skills="Python, FastAPI, SQL, PostgreSQL, Docker, REST API, Git, Scikit-Learn",
                min_experience=2.0,
                education="Bachelor's Degree in CSE / IT",
                location="Remote / Hybrid",
                salary="$90,000 - $120,000"
            )
            db.add(job1)
            db.commit()
            db.refresh(job1)

        job2 = db.query(Job).filter(Job.title == "Full Stack React & Node Developer").first()
        if not job2:
            job2 = Job(
                title="Full Stack React & Node Developer",
                description="Seeking a Full Stack Developer skilled in React.js, Node.js, Express, MongoDB, JavaScript, and REST APIs.",
                skills="React, Node.js, JavaScript, HTML, CSS, MongoDB, REST API, Git",
                min_experience=2.0,
                education="B.Tech / B.E",
                location="On-site / Bangalore",
                salary="$70,000 - $95,000"
            )
            db.add(job2)
            db.commit()

        print("3. Seeding Sample Resumes & Candidates...")
        for sample in SAMPLE_RESUMES:
            file_path = os.path.join(UPLOAD_DIR, sample["filename"])
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(sample["text"].strip())

            # Check if candidate already seeded
            parsed_text = parse_resume_file(file_path)
            info = extract_candidate_info(parsed_text)
            
            existing = db.query(Candidate).filter(Candidate.email == info.get("email")).first()
            if not existing:
                exp_yrs = extract_experience(parsed_text)
                skills_found = extract_skills(parsed_text)

                candidate = Candidate(
                    name=info.get("name"),
                    email=info.get("email"),
                    phone=info.get("phone"),
                    experience_years=exp_yrs,
                    education=info.get("education"),
                    projects=info.get("projects"),
                    certifications=info.get("certifications"),
                    resume_path=file_path,
                    github=info.get("github"),
                    linkedin=info.get("linkedin"),
                    status="Pending"
                )
                db.add(candidate)
                db.commit()
                db.refresh(candidate)

                for sk in skills_found:
                    db.add(Skill(candidate_id=candidate.id, skill_name=sk))
                db.commit()

        print("4. Executing Initial AI Screening for Job #1...")
        job_text = f"{job1.title} {job1.description} {job1.skills}"
        job_req_skills = [s.strip() for s in job1.skills.split(",")]
        
        all_candidates = db.query(Candidate).all()
        for cand in all_candidates:
            res_text = parse_resume_file(cand.resume_path)
            cand_skills = [sk.skill_name for sk in cand.skills]
            
            sim_score = compute_similarity(job_text, res_text)
            score_eval = calculate_candidate_score(
                candidate_skills=cand_skills,
                candidate_exp=cand.experience_years,
                candidate_edu=cand.education or "",
                has_projects=bool(cand.projects),
                has_certs=bool(cand.certifications),
                job_required_skills=job_req_skills,
                job_min_exp=job1.min_experience,
                semantic_matching_score=sim_score
            )

            screening = Screening(
                candidate_id=cand.id,
                job_id=job1.id,
                matching_score=sim_score,
                skills_score=score_eval["skills_score"],
                experience_score=score_eval["experience_score"],
                education_score=score_eval["education_score"],
                projects_score=score_eval["projects_score"],
                certs_score=score_eval["certs_score"],
                final_score=score_eval["final_score"],
                remarks=score_eval["remarks"],
                recommendation=score_eval["recommendation"],
                status="Evaluated"
            )
            db.add(screening)
            cand.score = score_eval["final_score"]
            db.commit()

        # Update Ranks
        screenings = db.query(Screening).filter(Screening.job_id == job1.id).order_by(Screening.final_score.desc()).all()
        for r_idx, scr in enumerate(screenings, start=1):
            scr.rank = r_idx
            cand = db.query(Candidate).filter(Candidate.id == scr.candidate_id).first()
            if cand:
                cand.rank = r_idx
        db.commit()

        print("Database Seeding Completed Successfully!")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
