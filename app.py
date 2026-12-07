import os

from flask import Flask, render_template, request

import db
from analyzer import analyze_resume
from utils import allowed_file, extract_text

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB limit

# Create the table when the app starts
db.init_db()


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html", error=None)


@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files.get("resume")
    jd_text = request.form.get("job_description", "").strip()

    if not file or file.filename == "":
        return render_template("index.html", error="Please upload your resume.")
    if not allowed_file(file.filename):
        return render_template("index.html", error="Only PDF or TXT files are allowed.")
    if len(jd_text) < 30:
        return render_template("index.html", error="Please paste a proper job description.")

    try:
        resume_text = extract_text(file)
    except Exception:
        return render_template("index.html", error="Could not read the file. Try another PDF.")

    if len(resume_text.strip()) < 50:
        return render_template(
            "index.html",
            error="No text found. Your PDF may be a scanned image. Use a text-based PDF.",
        )

    result = analyze_resume(resume_text, jd_text)

    # Save only the results (never the resume text) to MySQL
    db.save_analysis(result)

    return render_template("result.html", r=result)


@app.route("/history")
def history():
    rows = db.get_recent(20)
    stats = db.get_stats()
    return render_template("history.html", rows=rows, stats=stats)


@app.errorhandler(413)
def too_large(e):
    return render_template("index.html", error="File too large. Maximum size is 2 MB."), 413


if __name__ == "__main__":
    app.run(debug=True)