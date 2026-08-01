import re

def clean_text(text: str) -> str:
    """
    Cleans raw resume or JD text:
    - Removes non-ASCII characters
    - Normalizes whitespace and newlines
    - Strips unwanted trailing/leading symbols
    """
    if not text:
        return ""
    
    # Replace newlines with spaces
    text = re.sub(r'[\r\n]+', ' ', text)
    # Remove non-printable / special non-ASCII characters
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    # Remove extra spaces
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()
