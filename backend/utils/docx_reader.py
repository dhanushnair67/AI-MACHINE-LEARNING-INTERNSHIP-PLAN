import docx

def read_docx(file_path: str) -> str:
    """
    Extracts text from DOCX file using python-docx.
    """
    text = ""
    try:
        doc = docx.Document(file_path)
        full_text = []
        for para in doc.paragraphs:
            if para.text:
                full_text.append(para.text)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text:
                        full_text.append(cell.text)
        text = "\n".join(full_text)
    except Exception as e:
        print(f"Error reading docx {file_path}: {e}")
    return text
