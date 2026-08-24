from flask import Flask, render_template, request
from resume_screening import screen_resume
from database import save_result, get_results
from PyPDF2 import PdfReader

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/screen", methods=["POST"])
def screen():

    # Check resume
    if "resume" not in request.files:
        return render_template(
            "index.html",
            error="Please upload a resume."
        )

    resume = request.files["resume"]

    if resume.filename == "":
        return render_template(
            "index.html",
            error="Please select a resume file."
        )

    # Check job description
    job_description = request.form.get("job_description", "").strip()

    if not job_description:
        return render_template(
            "index.html",
            error="Please enter a job description."
        )

    # Check file type
    allowed_extensions = (".pdf", ".txt")

    if not resume.filename.lower().endswith(allowed_extensions):
        return render_template(
            "index.html",
            error="Only PDF and TXT files are allowed."
        )

    try:

        # Read resume
        if resume.filename.lower().endswith(".pdf"):

            reader = PdfReader(resume)
            resume_text = ""

            for page in reader.pages:
                text = page.extract_text()

                if text:
                    resume_text += text

        else:

            resume_text = resume.read().decode("utf-8")

        # Check extracted text
        if not resume_text.strip():
            return render_template(
                "index.html",
                error="Could not read any text from the resume."
            )

        # AI Resume Screening
        match_percentage, matched_skills, recommendation = screen_resume(
            resume_text,
            job_description
        )

        # Save result in database
        save_result(
            resume.filename,
            job_description,
            match_percentage,
            ", ".join(matched_skills),
            recommendation
        )

        # Show result
        return render_template(
            "index.html",
            match_percentage=match_percentage,
            matched_skills=matched_skills,
            recommendation=recommendation
        )

    except Exception as e:

        print("Error:", e)

        return render_template(
            "index.html",
            error="Something went wrong while screening the resume."
        )


@app.route("/history")
def history():

    results = get_results()

    return render_template(
        "history.html",
        results=results
    )


if __name__ == "__main__":
    app.run(debug=True)