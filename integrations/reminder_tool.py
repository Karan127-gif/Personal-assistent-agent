import sqlite3
from datetime import datetime

DB_PATH = "reminders.db"

def _init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            remind_time TEXT NOT NULL,
            created_at TEXT NOT NULL,
            is_done INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

_init_db()

def set_reminder_for_user(user_id, message: str, remind_time: str) -> str:
    try:
        datetime.fromisoformat(remind_time)
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO reminders (user_id, message, remind_time, created_at) VALUES (?, ?, ?, ?)",
            (user_id, message, remind_time, datetime.now().isoformat())
        )
        conn.commit()
        conn.close()
        return f"Reminder set: '{message}' at {remind_time}"
    except ValueError:
        return "Reminder time ka format sahi nahi hai."
    except Exception as e:
        return f"Reminder save nahi ho paya: {str(e)}"

def list_reminders_raw_for_user(user_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT id, message, remind_time, is_done FROM reminders WHERE user_id = ? ORDER BY remind_time", (user_id,))
        rows = cursor.fetchall()
        conn.close()
        return [{"id": r[0], "message": r[1], "remind_time": r[2], "is_done": bool(r[3])} for r in rows]
    except Exception:
        return []

def get_due_reminders_all_users():
    """Background loop ke liye — sabhi users ke due reminders (user_id samet)."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("SELECT id, user_id, message, remind_time FROM reminders WHERE is_done = 0 AND remind_time <= ?", (now,))
        rows = cursor.fetchall()
        conn.close()
        return rows
    except Exception:
        return []

def mark_reminder_done(reminder_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE reminders SET is_done = 1 WHERE id = ?", (reminder_id,))
    conn.commit()
    conn.close()