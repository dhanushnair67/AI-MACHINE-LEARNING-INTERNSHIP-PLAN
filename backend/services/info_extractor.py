import re
from typing import Dict, Any

def extract_candidate_info(text: str) -> Dict[str, Any]:
    """
    Extracts Candidate Name, Email, Phone, Education, LinkedIn, GitHub, Projects, Certifications.
    """
    info = {
        "name": "Candidate",
        "email": None,
        "phone": None,
        "education": "Bachelor's Degree",
        "github": None,
        "linkedin": None,
        "projects": None,
        "certifications": None
    }

    if not text:
        return info

    # 1. Email Extraction
    email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    if email_match:
        info["email"] = email_match.group(0)

    # 2. Phone Extraction
    phone_match = re.search(r'(\+?\d{1,3}[\s\-]?)?\(?\d{3}\)?[\s\-]?\d{3}[\s\-]?\d{4}', text)
    if phone_match:
        info["phone"] = phone_match.group(0)

    # 3. LinkedIn & GitHub URLs
    linkedin_match = re.search(r'(https?://[a-zA-Z0-9._/\-]*linkedin\.com/[a-zA-Z0-9._/\-]+)', text, re.IGNORECASE)
    if linkedin_match:
        info["linkedin"] = linkedin_match.group(0)

    github_match = re.search(r'(https?://[a-zA-Z0-9._/\-]*github\.com/[a-zA-Z0-9._/\-]+)', text, re.IGNORECASE)
    if github_match:
        info["github"] = github_match.group(0)

    # 4. Name Extraction (First line or near top if looks like name)
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if lines:
        first_line = lines[0]
        # If first line is short and doesn't contain contact symbols, treat as name
        if len(first_line.split()) <= 4 and not re.search(r'[@\d]', first_line) and len(first_line) < 40:
            info["name"] = first_line.title()
        elif len(lines) > 1 and len(lines[1].split()) <= 4 and not re.search(r'[@\d]', lines[1]) and len(lines[1]) < 40:
            info["name"] = lines[1].title()

    # 5. Education Degree Extraction
    education_keywords = [
        "Ph.D", "PhD", "Master", "M.Tech", "M.S", "MS", "M.Sc", "MCA", "MBA",
        "Bachelor", "B.Tech", "B.E", "BE", "B.S", "BS", "B.Sc", "BCA", "Diploma"
    ]
    for edu in education_keywords:
        if re.search(rf'\b{re.escape(edu)}\b', text, re.IGNORECASE):
            info["education"] = edu
            break

    # 6. Projects Section Extraction
    proj_match = re.search(r'(?:projects|personal projects|key projects)\s*[:\-]?\s*(.*?)(?=(?:skills|experience|education|certifications|achievements|$))', text, re.IGNORECASE | re.DOTALL)
    if proj_match:
        info["projects"] = proj_match.group(1).strip()[:300]

    # 7. Certifications Section Extraction
    cert_match = re.search(r'(?:certifications|certificates|licenses)\s*[:\-]?\s*(.*?)(?=(?:skills|experience|education|projects|achievements|$))', text, re.IGNORECASE | re.DOTALL)
    if cert_match:
        info["certifications"] = cert_match.group(1).strip()[:300]

    return info
