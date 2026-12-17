
import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "cerevia.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():

    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS analyses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            image_url TEXT NOT NULL,
            prediction TEXT NOT NULL,
            confidence REAL NOT NULL,
            probabilities TEXT NOT NULL,
            analysis_time REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

    print("Database initialized successfully!")


def save_analysis(filename, image_url, result):

    conn = get_connection()

    cursor = conn.execute("""
        INSERT INTO analyses (
            filename,
            image_url,
            prediction,
            confidence,
            probabilities,
            analysis_time,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        filename,
        image_url,
        result["prediction"],
        result["confidence"],
        json.dumps(result["probabilities"]),
        result["analysis_time"],
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    analysis_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return analysis_id


def get_all_analyses():

    conn = get_connection()

    rows = conn.execute("""
        SELECT * FROM analyses
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return rows


def get_analysis(analysis_id):

    conn = get_connection()

    row = conn.execute("""
        SELECT * FROM analyses
        WHERE id = ?
    """, (analysis_id,)).fetchone()

    conn.close()

    return row


if __name__ == "__main__":
    init_db()
