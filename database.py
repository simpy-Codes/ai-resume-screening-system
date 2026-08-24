import sqlite3


def create_database():

    connection = sqlite3.connect("database.db")

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS screening_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_name TEXT NOT NULL,
            job_description TEXT NOT NULL,
            match_score REAL NOT NULL,
            matched_skills TEXT,
            recommendation TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_result(
    resume_name,
    job_description,
    match_score,
    matched_skills,
    recommendation
):

    connection = sqlite3.connect("database.db")

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO screening_results
        (resume_name, job_description, match_score, matched_skills, recommendation)
        VALUES (?, ?, ?, ?, ?)
    """, (
        resume_name,
        job_description,
        match_score,
        matched_skills,
        recommendation
    ))

    connection.commit()
    connection.close()


def get_results():

    connection = sqlite3.connect("database.db")

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM screening_results
        ORDER BY id DESC
    """)

    results = cursor.fetchall()

    connection.close()

    return results
create_database()