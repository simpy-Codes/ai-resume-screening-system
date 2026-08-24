import pandas as pd
import numpy as np
import re


def screen_resume(resume_text, job_description):

    resume_text = str(resume_text).strip()
    job_description = str(job_description).strip()

    skills = [
        "C++",
        "Python",
        "Pandas",
        "NumPy",
        "Machine Learning",
        "Scikit-learn",
        "Data Analysis",
        "HTML",
        "CSS",
        "SQL",
        "JavaScript",
        "Java",
        "C"
    ]

    resume_lower = resume_text.lower()
    job_lower = job_description.lower()

    def contains_skill(text, skill):

        skill_lower = skill.lower()

        pattern = r'(?<!\w)' + re.escape(skill_lower) + r'(?!\w)'

        return re.search(pattern, text) is not None

    required_skills = []

    for skill in skills:
        if contains_skill(job_lower, skill):
            required_skills.append(skill)

    matched_skills = []

    for skill in required_skills:
        if contains_skill(resume_lower, skill):
            matched_skills.append(skill)

    # Match Score
    if len(required_skills) > 0:
        match_percentage = (
            len(matched_skills) / len(required_skills)
        ) * 100
    else:
        match_percentage = 0

    # Recommendation
    if match_percentage >= 70:
        recommendation = "Highly Suitable"
    elif match_percentage > 0:
        recommendation = "Suitable"
    else:
        recommendation = "Not Suitable"

    return (
        round(match_percentage, 2),
        matched_skills,
        recommendation
    )
    