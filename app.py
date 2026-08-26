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

    # Check resumes
    resumes = request.files.getlist("resume")

    if not resumes:
        return render_template(
            "index.html",
            error="Please upload at least one resume."
        )

    # Remove empty files
    resumes = [
        resume for resume in resumes
        if resume.filename.strip() != ""
    ]

    if not resumes:
        return render_template(
            "index.html",
            error="Please select at least one resume file."
        )

    # Check job description
    job_description = request.form.get(
        "job_description", ""
    ).strip()

    if not job_description:
        return render_template(
            "index.html",
            error="Please enter a job description."
        )

    # Allowed file types
    allowed_extensions = (".pdf", ".txt")

    results = []
    errors = []

    # Process every resume
    for resume in resumes:

        filename = resume.filename

        # Check file type
        if not filename.lower().endswith(
            allowed_extensions
        ):
            errors.append(
                f"{filename}: Only PDF and TXT files are allowed."
            )
            continue

        try:

            # -----------------------------
            # Read PDF Resume
            # -----------------------------
            if filename.lower().endswith(".pdf"):

                reader = PdfReader(resume)

                resume_text = ""

                for page in reader.pages:

                    text = page.extract_text()

                    if text:
                        resume_text += text + "\n"

            # -----------------------------
            # Read TXT Resume
            # -----------------------------
            else:

                resume_text = resume.read().decode(
                    "utf-8",
                    errors="ignore"
                )

            # Check extracted text
            if not resume_text.strip():

                errors.append(
                    f"{filename}: Could not read any text from the resume."
                )

                continue

            # -----------------------------
            # AI Resume Screening
            # -----------------------------
            match_percentage, matched_skills, recommendation = (
                screen_resume(
                    resume_text,
                    job_description
                )
            )

            # -----------------------------
            # Save result in database
            # -----------------------------
            save_result(
                filename,
                job_description,
                match_percentage,
                ", ".join(matched_skills),
                recommendation
            )

            # -----------------------------
            # Store result for webpage
            # -----------------------------
            results.append({
                "resume_name": filename,
                "match_percentage": match_percentage,
                "matched_skills": matched_skills,
                "recommendation": recommendation
            })

        except Exception as e:

            print(f"Error processing {filename}: {e}")

            errors.append(
                f"{filename}: Could not process this resume."
            )

    # If no resume was successfully processed
    if not results:

        return render_template(
            "index.html",
            error="No resume could be processed.",
            errors=errors
        )

    # Show all results
    return render_template(
        "index.html",
        results=results,
        errors=errors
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