import sqlite3
import json
from datetime import datetime

DB_PATH = "users.db"
DEFAULT_CREDITS = 50

def init_user_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            google_id TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            name TEXT,
            google_tokens TEXT,
            credits INTEGER DEFAULT 50,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_user_db()

def get_or_create_user(google_id: str, email: str, name: str, tokens: dict):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE google_id = ?", (google_id,))
    row = cursor.fetchone()

    tokens_json = json.dumps(tokens)

    if row:
        user_id = row[0]
        cursor.execute("UPDATE users SET google_tokens = ? WHERE id = ?", (tokens_json, user_id))
        conn.commit()
    else:
        cursor.execute(
            "INSERT INTO users (google_id, email, name, google_tokens, credits, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (google_id, email, name, tokens_json, DEFAULT_CREDITS, datetime.now().isoformat())
        )
        conn.commit()
        user_id = cursor.lastrowid

    conn.close()
    return user_id

def get_user_by_id(user_id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, google_id, email, name, google_tokens, credits FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"id": row[0], "google_id": row[1], "email": row[2], "name": row[3], "google_tokens": json.loads(row[4]), "credits": row[5]}
    return None

def get_credits(user_id: int) -> int:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT credits FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0

def deduct_credit(user_id: int) -> bool:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT credits FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    if not row or row[0] <= 0:
        conn.close()
        return False
    cursor.execute("UPDATE users SET credits = credits - 1 WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True