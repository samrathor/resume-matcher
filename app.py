from pathlib import Path

from docx import Document
from flask import Flask, render_template, request
from pypdf import PdfReader

from matcher import recommend_roles

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


def read_resume(upload):
    extension = Path(upload.filename).suffix.lower()
    if extension not in {".pdf", ".docx"}:
        raise ValueError("Choose a PDF or DOCX resume.")

    try:
        if extension == ".pdf":
            pages = PdfReader(upload.stream).pages
            parts = [page.extract_text() or "" for page in pages]
        else:
            document = Document(upload.stream)
            parts = [paragraph.text for paragraph in document.paragraphs]
            for table in document.tables:
                parts.extend(cell.text for row in table.rows for cell in row.cells)
    except Exception as exc:
        raise ValueError("This file could not be read. Try an unlocked PDF or DOCX.") from exc

    text = "\n".join(parts).strip()
    if not text:
        raise ValueError("This file has no readable text. Use a text-based PDF or DOCX.")
    return text


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html")
    upload = request.files.get("resume")
    if not upload or not upload.filename:
        return render_template("index.html", error="Select a resume first."), 400
    try:
        text = read_resume(upload)
    except ValueError as exc:
        return render_template("index.html", error=str(exc)), 400
    try:
        roles = recommend_roles(text)
    except RuntimeError as exc:
        app.logger.warning("Matching unavailable: %s", exc)
        return render_template("index.html", error=str(exc)), 503
    return render_template("index.html", roles=roles, filename=upload.filename)


@app.errorhandler(413)
def file_too_large(error):
    return render_template("index.html", error="Choose a resume smaller than 10 MB."), 413


if __name__ == "__main__":
    app.run()
