import os
import json
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():

    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        port=int(os.getenv("MYSQL_PORT", 3306))
    )


# 1. Save uploaded resume
def save_resume(filename, extracted_text):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
    INSERT INTO resumes (filename, extracted_text)
    VALUES (%s, %s)
    """

    cursor.execute(query, (filename, extracted_text))

    resume_id = cursor.lastrowid

    connection.commit()
    cursor.close()
    connection.close()

    return resume_id


# 2. Save ATS results
def save_ats_result(resume_id, ats_result):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
    INSERT INTO ats_results
    (resume_id, ats_score, score_breakdown, suggestions)
    VALUES (%s, %s, %s, %s)
    """

    cursor.execute(
        query,
        (
            resume_id,
            ats_result.get("ats_score", 0),
            json.dumps(ats_result.get("score_breakdown", {})),
            json.dumps(ats_result.get("suggestions", []))
        )
    )

    connection.commit()
    cursor.close()
    connection.close()


# 3. Save Gemini AI review
def save_ai_review(resume_id, feedback, review_type="Resume Review"):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
    INSERT INTO ai_reviews
    (resume_id, review_type, feedback)
    VALUES (%s, %s, %s)
    """

    cursor.execute(query, (resume_id, review_type, feedback))

    connection.commit()
    cursor.close()
    connection.close()


# 4. Save job description
def save_job_description(job_title, company_name, description):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
    INSERT INTO job_descriptions
    (job_title, company_name, description)
    VALUES (%s, %s, %s)
    """

    cursor.execute(query, (job_title, company_name, description))

    job_id = cursor.lastrowid

    connection.commit()
    cursor.close()
    connection.close()

    return job_id


# 5. Save job match results
def save_job_match(resume_id, job_id, match_result, ai_advice=""):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
    INSERT INTO job_match_results
    (resume_id, job_id, match_percentage,
     matched_skills, missing_skills, ai_advice)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor.execute(
        query,
        (
            resume_id,
            job_id,
            match_result.get("match_percentage", 0),
            json.dumps(match_result.get("matched_skills", [])),
            json.dumps(match_result.get("missing_skills", [])),
            ai_advice
        )
    )

    connection.commit()
    cursor.close()
    connection.close()


# 6. Retrieve resume history
def get_resume_history():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT
        r.resume_id,
        r.filename,
        r.uploaded_at,
        a.ats_score
    FROM resumes r
    LEFT JOIN ats_results a
        ON r.resume_id = a.resume_id
    ORDER BY r.uploaded_at DESC
    """

    cursor.execute(query)
    results = cursor.fetchall()

    cursor.close()
    connection.close()

    return results


# 7. Delete a single resume (and cascaded child records)
def delete_resume(resume_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = "DELETE FROM resumes WHERE resume_id = %s"
    cursor.execute(query, (resume_id,))
    deleted_rows = cursor.rowcount

    connection.commit()
    cursor.close()
    connection.close()

    return deleted_rows > 0


# 8. Clear all resume history
def clear_all_history():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM resumes WHERE resume_id > 0")
    deleted_rows = cursor.rowcount

    connection.commit()
    cursor.close()
    connection.close()

    return deleted_rows