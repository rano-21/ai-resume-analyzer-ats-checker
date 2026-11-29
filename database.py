import os
import json
from datetime import datetime
import mysql.connector
from dotenv import load_dotenv
import streamlit as st

load_dotenv()


def _get_secret(key, default=None):
    val = os.getenv(key)
    if val:
        return val
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return default


def is_db_configured():
    host = _get_secret("MYSQL_HOST")
    user = _get_secret("MYSQL_USER")
    database = _get_secret("MYSQL_DATABASE")
    if not (host and user and database):
        return False
    # Ignore localhost when running on Linux cloud servers
    if os.name != "nt" and host in ("localhost", "127.0.0.1"):
        return False
    return True


def get_db_connection():
    if not is_db_configured():
        return None
    try:
        return mysql.connector.connect(
            host=_get_secret("MYSQL_HOST"),
            user=_get_secret("MYSQL_USER"),
            password=_get_secret("MYSQL_PASSWORD", ""),
            database=_get_secret("MYSQL_DATABASE"),
            port=int(_get_secret("MYSQL_PORT", 3306)),
            connection_timeout=5,
        )
    except Exception:
        return None


def _session_store():
    if "resumeiq_session_db" not in st.session_state:
        st.session_state["resumeiq_session_db"] = {
            "next_resume_id": 1,
            "next_job_id": 1,
            "resumes": [],
            "ai_reviews": [],
            "job_descriptions": [],
            "job_matches": [],
        }
    return st.session_state["resumeiq_session_db"]


# 1. Save uploaded resume
def save_resume(filename, extracted_text):
    connection = get_db_connection()
    if connection is None:
        store = _session_store()
        resume_id = store["next_resume_id"]
        store["next_resume_id"] += 1
        store["resumes"].insert(
            0,
            {
                "resume_id": resume_id,
                "filename": filename,
                "extracted_text": extracted_text,
                "uploaded_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "ats_score": 0,
                "score_breakdown": {},
                "suggestions": [],
            },
        )
        return resume_id

    try:
        cursor = connection.cursor()
        query = """
        INSERT INTO resumes (filename, extracted_text)
        VALUES (%s, %s)
        """
        cursor.execute(query, (filename, extracted_text))
        resume_id = cursor.lastrowid
        connection.commit()
        cursor.close()
        return resume_id
    except Exception:
        return None
    finally:
        connection.close()


# 2. Save ATS results
def save_ats_result(resume_id, ats_result):
    if not resume_id:
        return

    connection = get_db_connection()
    if connection is None:
        store = _session_store()
        for item in store["resumes"]:
            if item["resume_id"] == resume_id:
                item["ats_score"] = ats_result.get("ats_score", 0)
                item["score_breakdown"] = ats_result.get("score_breakdown", {})
                item["suggestions"] = ats_result.get("suggestions", [])
                break
        return

    try:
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
                json.dumps(ats_result.get("suggestions", [])),
            ),
        )
        connection.commit()
        cursor.close()
    except Exception:
        pass
    finally:
        connection.close()


# 3. Save Gemini AI review
def save_ai_review(resume_id, feedback, review_type="Resume Review"):
    if not resume_id:
        return

    connection = get_db_connection()
    if connection is None:
        store = _session_store()
        store["ai_reviews"].append(
            {
                "resume_id": resume_id,
                "review_type": review_type,
                "feedback": feedback,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )
        return

    try:
        cursor = connection.cursor()
        query = """
        INSERT INTO ai_reviews
        (resume_id, review_type, feedback)
        VALUES (%s, %s, %s)
        """
        cursor.execute(query, (resume_id, review_type, feedback))
        connection.commit()
        cursor.close()
    except Exception:
        pass
    finally:
        connection.close()


# 4. Save job description
def save_job_description(job_title, company_name, description):
    connection = get_db_connection()
    if connection is None:
        store = _session_store()
        job_id = store["next_job_id"]
        store["next_job_id"] += 1
        store["job_descriptions"].append(
            {
                "job_id": job_id,
                "job_title": job_title,
                "company_name": company_name,
                "description": description,
            }
        )
        return job_id

    try:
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
        return job_id
    except Exception:
        return None
    finally:
        connection.close()


# 5. Save job match results
def save_job_match(resume_id, job_id, match_result, ai_advice=""):
    if not resume_id or not job_id:
        return

    connection = get_db_connection()
    if connection is None:
        store = _session_store()
        store["job_matches"].append(
            {
                "resume_id": resume_id,
                "job_id": job_id,
                "match_percentage": match_result.get("match_percentage", 0),
                "matched_skills": match_result.get("matched_skills", []),
                "missing_skills": match_result.get("missing_skills", []),
                "ai_advice": ai_advice,
            }
        )
        return

    try:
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
                ai_advice,
            ),
        )
        connection.commit()
        cursor.close()
    except Exception:
        pass
    finally:
        connection.close()


# 6. Retrieve resume history
def get_resume_history():
    connection = get_db_connection()
    if connection is None:
        store = _session_store()
        return [
            {
                "resume_id": item["resume_id"],
                "filename": item["filename"],
                "uploaded_at": item["uploaded_at"],
                "ats_score": item["ats_score"],
            }
            for item in store["resumes"]
        ]

    try:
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
        return results
    except Exception:
        return []
    finally:
        connection.close()


# 7. Delete a single resume (and cascaded child records)
def delete_resume(resume_id):
    if not resume_id:
        return False

    connection = get_db_connection()
    if connection is None:
        store = _session_store()
        before = len(store["resumes"])
        store["resumes"] = [
            item for item in store["resumes"] if item["resume_id"] != resume_id
        ]
        return len(store["resumes"]) < before

    try:
        cursor = connection.cursor()
        query = "DELETE FROM resumes WHERE resume_id = %s"
        cursor.execute(query, (resume_id,))
        deleted_rows = cursor.rowcount
        connection.commit()
        cursor.close()
        return deleted_rows > 0
    except Exception:
        return False
    finally:
        connection.close()


# 8. Clear all resume history
def clear_all_history():
    connection = get_db_connection()
    if connection is None:
        store = _session_store()
        count = len(store["resumes"])
        store["resumes"] = []
        return count

    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM resumes WHERE resume_id > 0")
        deleted_rows = cursor.rowcount
        connection.commit()
        cursor.close()
        return deleted_rows
    except Exception:
        return 0
    finally:
        connection.close()