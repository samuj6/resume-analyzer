from pypdf import PdfReader

ALLOWED_EXTENSIONS = {"pdf", "txt"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text(file):
    """Extract text from an uploaded PDF or TXT file."""
    filename = file.filename.lower()

    if filename.endswith(".pdf"):
        reader = PdfReader(file.stream)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    return file.read().decode("utf-8", errors="ignore")