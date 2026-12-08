import sqlite3
import json
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "student_data.db"

def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            mark REAL NOT NULL CHECK(mark >= 0 AND mark <= 100),
            FOREIGN KEY(subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
            UNIQUE(subject_id, title)
        )""")
        # Migrate the earlier prototype schema (subjects had a JSON marks column).
        subject_columns = [row["name"] for row in con.execute("PRAGMA table_info(subjects)").fetchall()]
        if "marks" in subject_columns:
            old_rows = con.execute("SELECT id, name, marks FROM subjects").fetchall()
            con.execute("ALTER TABLE subjects RENAME TO subjects_legacy")
            con.execute("""CREATE TABLE subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )""")
            for old in old_rows:
                con.execute("INSERT INTO subjects(id, name) VALUES (?, ?)", (old["id"], old["name"]))
                try:
                    old_marks = json.loads(old["marks"])
                except (TypeError, json.JSONDecodeError):
                    old_marks = []
                for number, mark in enumerate(old_marks, start=1):
                    con.execute(
                        "INSERT OR IGNORE INTO assessments(subject_id, title, mark) VALUES (?, ?, ?)",
                        (old["id"], f"Previous assessment {number}", float(mark))
                    )
            con.execute("DROP TABLE subjects_legacy")
        con.execute("""CREATE TABLE IF NOT EXISTS exams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            kind TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending'
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            hours REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Planned'
        )""")
        # Enable foreign-key enforcement for each connection.
        con.execute("PRAGMA foreign_keys = ON")

def add_assessment(subject_name, title, mark):
    with connect() as con:
        con.execute("PRAGMA foreign_keys = ON")
        con.execute("INSERT OR IGNORE INTO subjects(name) VALUES (?)", (subject_name.strip(),))
        row = con.execute("SELECT id FROM subjects WHERE name = ?", (subject_name.strip(),)).fetchone()
        con.execute(
            "INSERT INTO assessments(subject_id, title, mark) VALUES (?, ?, ?)",
            (row["id"], title.strip(), float(mark))
        )

def get_subjects():
    with connect() as con:
        rows = con.execute("""
            SELECT s.id, s.name, a.id AS assessment_id, a.title, a.mark
            FROM subjects s
            LEFT JOIN assessments a ON a.subject_id = s.id
            ORDER BY s.name, a.id
        """).fetchall()

    grouped = {}
    for row in rows:
        subject = grouped.setdefault(row["id"], {
            "id": row["id"], "name": row["name"], "assessments": [], "marks": [], "average": 0
        })
        if row["assessment_id"] is not None:
            subject["assessments"].append({
                "id": row["assessment_id"], "title": row["title"], "mark": row["mark"]
            })
            subject["marks"].append(row["mark"])

    result = []
    for subject in grouped.values():
        marks = subject["marks"]
        subject["average"] = sum(marks) / len(marks) if marks else 0
        result.append(subject)
    return result

def delete_subject(subject_id):
    with connect() as con:
        con.execute("PRAGMA foreign_keys = ON")
        con.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))

def add_exam(title, kind, due_date):
    with connect() as con:
        con.execute("INSERT INTO exams(title, kind, due_date) VALUES (?, ?, ?)",
                    (title, kind, due_date))

def get_exams():
    with connect() as con:
        rows = con.execute("SELECT * FROM exams ORDER BY due_date").fetchall()
    return [dict(r) for r in rows]

def update_exam_status(item_id, status):
    with connect() as con:
        con.execute("UPDATE exams SET status = ? WHERE id = ?", (status, item_id))

def delete_exam(item_id):
    with connect() as con:
        con.execute("DELETE FROM exams WHERE id = ?", (item_id,))

def add_study_session(subject, hours):
    with connect() as con:
        con.execute("INSERT INTO study_sessions(subject, hours) VALUES (?, ?)", (subject, hours))

def get_study_sessions():
    with connect() as con:
        rows = con.execute("SELECT * FROM study_sessions ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]

def update_session_status(session_id, status):
    with connect() as con:
        con.execute("UPDATE study_sessions SET status = ? WHERE id = ?", (status, session_id))
