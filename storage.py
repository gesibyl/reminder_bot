import sqlite3

DB = "reminders.db"

def init():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            time TEXT NOT NULL,
            sent INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

def add(user_id, text, time):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO reminders (user_id, text, time) VALUES (?, ?, ?)",
        (user_id, text, time)
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id

def get_all(user_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(
        "SELECT id, text, time FROM reminders WHERE user_id = ? AND sent = 0",
        (user_id,)
    )
    rows = cur.fetchall()
    conn.close()
    return rows

def delete(user_id, reminder_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM reminders WHERE id = ? AND user_id = ?",
        (reminder_id, user_id)
    )
    conn.commit()
    conn.close()

def get_due(now_str):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(
        "SELECT id, user_id, text FROM reminders WHERE time <= ? AND sent = 0",
        (now_str,)
    )
    rows = cur.fetchall()
    conn.close()
    return rows

def mark_sent(reminder_id):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("UPDATE reminders SET sent = 1 WHERE id = ?", (reminder_id,))
    conn.commit()
    conn.close()