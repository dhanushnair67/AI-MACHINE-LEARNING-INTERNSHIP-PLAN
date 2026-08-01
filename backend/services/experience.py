import re

def extract_experience(text: str) -> float:
    """
    Extracts experience in years from text using regex pattern matching.
    Returns float value (e.g., 3.5 for '3 years 6 months' or 3.0 for '3+ years').
    """
    if not text:
        return 0.0

    # Pattern for explicit years and months: e.g. "3 years 6 months", "2 yrs 4 mos"
    ym_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:years?|yrs?)\s*(?:and)?\s*(\d+)\s*(?:months?|mos?)', text, re.IGNORECASE)
    if ym_match:
        years = float(ym_match.group(1))
        months = float(ym_match.group(2))
        return round(years + (months / 12.0), 1)

    # Pattern for years: e.g. "3.5 years", "5+ years", "2 yrs", "experience: 4 years"
    y_matches = re.findall(r'(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?|yr)\s*(?:of)?\s*(?:experience|exp)?', text, re.IGNORECASE)
    if y_matches:
        # Take the maximum mentioned experience if multiple exist
        years_list = [float(y) for y in y_matches]
        return max(years_list)

    # Pattern for "Experience: X years" or "Experience - X years"
    exp_header = re.search(r'experience\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)?', text, re.IGNORECASE)
    if exp_header:
        return float(exp_header.group(1))

    # Calculate from year ranges like 2020 - 2024
    year_ranges = re.findall(r'(20\d{2})\s*[\-\–\—\to]+\s*(20\d{2}|present|current)', text, re.IGNORECASE)
    if year_ranges:
        total_yrs = 0.0
        current_year = 2026 # Default current year
        for start_str, end_str in year_ranges:
            start_yr = int(start_str)
            end_yr = current_year if end_str.lower() in ["present", "current"] else int(end_str)
            diff = max(0, end_yr - start_yr)
            total_yrs += diff
        if total_yrs > 0:
            return float(total_yrs)

    return 0.0
