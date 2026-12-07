import json
import os

import certifi
import pymysql
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Open a connection to the MySQL database using settings from .env"""
    settings = dict(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        charset="utf8mb4",
        connect_timeout=10,
        cursorclass=pymysql.cursors.DictCursor,
    )

    if os.getenv("DB_SSL", "true").lower() == "true":
        settings["ssl_ca"] = certifi.where()
        settings["ssl_verify_cert"] = True
        settings["ssl_verify_identity"] = True

    return pymysql.connect(**settings)


def init_db():
    """Create the table if it does not exist yet."""
    sql = """
    CREATE TABLE IF NOT EXISTS analyses (
        id INT AUTO_INCREMENT PRIMARY KEY,
        score FLOAT NOT NULL,
        verdict VARCHAR(30) NOT NULL,
        skill_score FLOAT NOT NULL,
        similarity_score FLOAT NOT NULL,
        matched_skills TEXT,
        missing_skills TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """
    try:
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(sql)
            conn.commit()
        finally:
            conn.close()
        print("Database ready.")
        return True
    except Exception as e:
        print("Database setup failed:", e)
        return False


def save_analysis(result):
    """Save one analysis result. Returns True if saved, False if failed."""
    sql = """
    INSERT INTO analyses
        (score, verdict, skill_score, similarity_score, matched_skills, missing_skills)
    VALUES (%s, %s, %s, %s, %s, %s)
    """
    try:
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    sql,
                    (
                        result["score"],
                        result["verdict"],
                        result["skill_score"],
                        result["similarity_score"],
                        json.dumps(result["matched"]),
                        json.dumps(result["missing"]),
                    ),
                )
            conn.commit()
        finally:
            conn.close()
        return True
    except Exception as e:
        print("Could not save analysis:", e)
        return False


def get_recent(limit=20):
    """Return the most recent analyses (newest first)."""
    try:
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM analyses ORDER BY id DESC LIMIT %s", (limit,)
                )
                rows = cur.fetchall()
        finally:
            conn.close()
    except Exception as e:
        print("Could not read history:", e)
        return None

    for row in rows:
        row["matched_skills"] = json.loads(row["matched_skills"] or "[]")
        row["missing_skills"] = json.loads(row["missing_skills"] or "[]")
        row["created_at"] = row["created_at"].strftime("%d %b %Y, %H:%M")
    return rows


def get_stats():
    """Return total analyses and average score."""
    try:
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) AS total, AVG(score) AS avg_score FROM analyses")
                row = cur.fetchone()
        finally:
            conn.close()
        return {
            "total": row["total"],
            "avg_score": round(row["avg_score"], 1) if row["avg_score"] is not None else 0,
        }
    except Exception as e:
        print("Could not read stats:", e)
        return None