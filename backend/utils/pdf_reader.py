import pdfplumber
import PyPDF2

def read_pdf(file_path: str) -> str:
    """
    Extracts text from PDF file using pdfplumber, falling back to PyPDF2.
    """
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
    except Exception as e:
        print(f"pdfplumber failed for {file_path}: {e}, falling back to PyPDF2.")
        try:
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
        except Exception as e2:
            print(f"PyPDF2 also failed for {file_path}: {e2}")
            
    return text
