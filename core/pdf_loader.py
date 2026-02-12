from pypdf import PdfReader

def extract_text(uploaded_file):
    """
    Extracts text from Streamlit UploadedFile.
    Supports PDF and TXT.
    """
    if uploaded_file.type == "application/pdf":
        reader = PdfReader(uploaded_file)
        return "\n".join(
            page.extract_text() or "" for page in reader.pages
        )

    if uploaded_file.type == "text/plain":
        return uploaded_file.read().decode("utf-8")

    raise ValueError("Unsupported file type")
