import sqlite3
import os
from datetime import datetime

DB_PATH = 'cv_screening.db'


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            requirements TEXT,
            skills TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            resume_path TEXT,
            resume_text TEXT,
            uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS screening_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER,
            candidate_id INTEGER,
            score REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            summary TEXT,
            screened_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
            FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
        );
    ''')
    conn.commit()
    conn.close()


def save_job(title, description, requirements, skills):
    conn = get_db_connection()
    cursor = conn.execute(
        'INSERT INTO jobs (title, description, requirements, skills) VALUES (?, ?, ?, ?)',
        (title, description, requirements, skills)
    )
    job_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return job_id


def get_all_jobs():
    conn = get_db_connection()
    jobs = conn.execute(
        '''SELECT j.*, COUNT(sr.id) as candidate_count 
           FROM jobs j LEFT JOIN screening_results sr ON j.id = sr.job_id 
           GROUP BY j.id ORDER BY j.created_at DESC'''
    ).fetchall()
    conn.close()
    return [dict(j) for j in jobs]


def get_job_by_id(job_id):
    conn = get_db_connection()
    job = conn.execute('SELECT * FROM jobs WHERE id = ?', (job_id,)).fetchone()
    conn.close()
    return dict(job) if job else None


def delete_job(job_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM jobs WHERE id = ?', (job_id,))
    conn.commit()
    conn.close()


def save_candidate(name, email, resume_path, resume_text):
    conn = get_db_connection()
    cursor = conn.execute(
        'INSERT INTO candidates (name, email, resume_path, resume_text) VALUES (?, ?, ?, ?)',
        (name, email, resume_path, resume_text)
    )
    cid = cursor.lastrowid
    conn.commit()
    conn.close()
    return cid


def get_candidates_by_job(job_id):
    conn = get_db_connection()
    candidates = conn.execute(
        '''SELECT c.*, sr.score, sr.matched_skills, sr.missing_skills, sr.summary
           FROM candidates c JOIN screening_results sr ON c.id = sr.candidate_id
           WHERE sr.job_id = ? ORDER BY sr.score DESC''',
        (job_id,)
    ).fetchall()
    conn.close()
    return [dict(c) for c in candidates]


def delete_candidate(candidate_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM candidates WHERE id = ?', (candidate_id,))
    conn.commit()
    conn.close()


def save_screening_result(job_id, candidate_id, score, matched_skills, missing_skills, summary):
    conn = get_db_connection()
    conn.execute(
        '''INSERT INTO screening_results (job_id, candidate_id, score, matched_skills, missing_skills, summary)
           VALUES (?, ?, ?, ?, ?, ?)''',
        (job_id, candidate_id, score, matched_skills, missing_skills, summary)
    )
    conn.commit()
    conn.close()


def get_results_by_job(job_id):
    conn = get_db_connection()
    results = conn.execute(
        '''SELECT c.name, c.email, sr.score, sr.matched_skills, sr.missing_skills, 
                  sr.summary, sr.screened_at, sr.id as result_id
           FROM screening_results sr JOIN candidates c ON sr.candidate_id = c.id
           WHERE sr.job_id = ? ORDER BY sr.score DESC''',
        (job_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in results]
