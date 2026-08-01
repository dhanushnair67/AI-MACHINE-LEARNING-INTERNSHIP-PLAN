import os
from backend.utils.pdf_reader import read_pdf
from backend.utils.docx_reader import read_docx
from backend.utils.cleaner import clean_text

def parse_resume_file(file_path: str) -> str:
    """
    Parses PDF or DOCX file, extracts raw text, and returns cleaned string.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = os.path.splitext(file_path)[1].lower()
    raw_text = ""
    
    if ext == ".pdf":
        raw_text = read_pdf(file_path)
    elif ext in [".docx", ".doc"]:
        raw_text = read_docx(file_path)
    else:
        # Fallback reading for plain text files
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                raw_text = f.read()
        except Exception as e:
            print(f"Failed to read file as plain text: {e}")

    cleaned = clean_text(raw_text)
    return cleaned
