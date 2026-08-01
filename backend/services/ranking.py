from typing import Dict, Any, List

def calculate_candidate_score(
    candidate_skills: List[str],
    candidate_exp: float,
    candidate_edu: str,
    has_projects: bool,
    has_certs: bool,
    job_required_skills: List[str],
    job_min_exp: float,
    semantic_matching_score: float
) -> Dict[str, Any]:
    """
    Computes scores based on the candidate scoring criteria:
    Skills (40%), Experience (25%), Education (15%), Projects (10%), Certifications (10%).
    Blends sub-scores with Semantic Vector Matching score to produce Final AI Score out of 100.
    Generates automatic AI evaluation summary.
    """

    # 1. Skills Score (0 - 40)
    skills_score = 0.0
    matched_skills = []
    missing_skills = []

    if job_required_skills:
        req_set = set(s.strip().lower() for s in job_required_skills if s.strip())
        cand_set = set(s.strip().lower() for s in candidate_skills)
        
        matches = req_set.intersection(cand_set)
        for s in candidate_skills:
            if s.lower() in matches:
                matched_skills.append(s)
        
        for req in job_required_skills:
            if req.strip().lower() not in cand_set:
                missing_skills.append(req.strip())

        if len(req_set) > 0:
            skills_score = round((len(matches) / len(req_set)) * 40.0, 1)
        else:
            skills_score = min(len(candidate_skills) * 8.0, 40.0)
    else:
        skills_score = min(len(candidate_skills) * 8.0, 40.0)

    # 2. Experience Score (0 - 25)
    experience_score = 0.0
    if job_min_exp <= 0:
        experience_score = 25.0
    else:
        if candidate_exp >= job_min_exp:
            experience_score = 25.0
        else:
            experience_score = round((candidate_exp / job_min_exp) * 25.0, 1)

    # 3. Education Score (0 - 15)
    education_score = 10.0
    edu_lower = (candidate_edu or "").lower()
    if any(deg in edu_lower for deg in ["phd", "ph.d", "master", "m.tech", "ms", "mca"]):
        education_score = 15.0
    elif any(deg in edu_lower for deg in ["bachelor", "b.tech", "be", "b.e", "bs", "bca"]):
        education_score = 12.0

    # 4. Projects Score (0 - 10)
    projects_score = 10.0 if has_projects else 5.0

    # 5. Certifications Score (0 - 10)
    certs_score = 10.0 if has_certs else 5.0

    # Weighted breakdown total (0-100)
    sub_total = skills_score + experience_score + education_score + projects_score + certs_score

    # Blended Final Score combining structured breakdown + AI Vector Semantic Match
    final_score = round((0.6 * sub_total) + (0.4 * semantic_matching_score), 1)
    final_score = min(max(final_score, 0.0), 100.0)

    # AI Recommendation & Remarks Generator
    remarks_list = []
    remarks_list.append(f"AI Semantic Match: {semantic_matching_score}%.")
    
    if matched_skills:
        top_matched = ", ".join(matched_skills[:4])
        remarks_list.append(f"Matching Skills: {top_matched}.")
    if missing_skills:
        top_missing = ", ".join(missing_skills[:3])
        remarks_list.append(f"Missing Required Skills: {top_missing}.")
        
    remarks_list.append(f"Experience: {candidate_exp} yrs (Required: {job_min_exp} yrs).")

    # Final AI Recommendation text
    if final_score >= 80:
        recommendation = f"Strong Candidate! High semantic match ({semantic_matching_score}%). Excellent fit for role. Highly recommended for immediate interview."
    elif final_score >= 65:
        recommendation = f"Good Candidate. Meets primary skill requirements with {candidate_exp} yrs experience. Suitable for screening interview."
    elif final_score >= 50:
        recommendation = f"Moderate Candidate. Matches some core skills but lacks certain required tech stack or experience."
    else:
        recommendation = f"Low Compatibility Candidate. Low matching score ({semantic_matching_score}%) and skill gap identified."

    return {
        "skills_score": skills_score,
        "experience_score": experience_score,
        "education_score": education_score,
        "projects_score": projects_score,
        "certs_score": certs_score,
        "final_score": final_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "remarks": " ".join(remarks_list),
        "recommendation": recommendation
    }
