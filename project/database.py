import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "pingpal.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create all tables if they do not already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            channel_id TEXT NOT NULL,
            message TEXT NOT NULL,
            remind_at TEXT NOT NULL,
            created_at TEXT NOT NULL,
            sent INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recurring_reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            channel_id TEXT NOT NULL,
            message TEXT NOT NULL,
            frequency TEXT NOT NULL,
            next_run TEXT NOT NULL,
            created_at TEXT NOT NULL,
            active INTEGER DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            task_text TEXT NOT NULL,
            due_date TEXT,
            completed INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# -------------------------
# One-time reminders
# -------------------------

def add_reminder(user_id, channel_id, message, remind_at):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO reminders (user_id, channel_id, message, remind_at, created_at, sent)
        VALUES (?, ?, ?, ?, ?, 0)
    """, (
        str(user_id),
        str(channel_id),
        message,
        remind_at,
        datetime.now().isoformat()
    ))

    reminder_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return reminder_id


def get_due_reminders(current_time):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM reminders
        WHERE sent = 0 AND remind_at <= ?
        ORDER BY remind_at ASC
    """, (current_time,))

    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_user_reminders(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM reminders
        WHERE user_id = ? AND sent = 0
        ORDER BY remind_at ASC
    """, (str(user_id),))

    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def mark_reminder_sent(reminder_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE reminders
        SET sent = 1
        WHERE id = ?
    """, (reminder_id,))

    conn.commit()
    conn.close()


def delete_reminder(reminder_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM reminders
        WHERE id = ? AND user_id = ?
    """, (reminder_id, str(user_id)))

    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


# -------------------------
# Recurring reminders
# -------------------------

def add_recurring_reminder(user_id, channel_id, message, frequency, next_run):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO recurring_reminders
        (user_id, channel_id, message, frequency, next_run, created_at, active)
        VALUES (?, ?, ?, ?, ?, ?, 1)
    """, (
        str(user_id),
        str(channel_id),
        message,
        frequency,
        next_run,
        datetime.now().isoformat()
    ))

    recurring_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return recurring_id


def get_due_recurring_reminders(current_time):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM recurring_reminders
        WHERE active = 1 AND next_run <= ?
        ORDER BY next_run ASC
    """, (current_time,))

    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_user_recurring_reminders(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM recurring_reminders
        WHERE user_id = ? AND active = 1
        ORDER BY next_run ASC
    """, (str(user_id),))

    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def update_recurring_next_run(reminder_id, next_run):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE recurring_reminders
        SET next_run = ?
        WHERE id = ?
    """, (next_run, reminder_id))

    conn.commit()
    conn.close()


def deactivate_recurring_reminder(reminder_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE recurring_reminders
        SET active = 0
        WHERE id = ? AND user_id = ?
    """, (reminder_id, str(user_id)))

    updated = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return updated


# -------------------------
# Tasks
# -------------------------

def add_task(user_id, task_text, due_date=None):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tasks (user_id, task_text, due_date, completed, created_at)
        VALUES (?, ?, ?, 0, ?)
    """, (
        str(user_id),
        task_text,
        due_date,
        datetime.now().isoformat()
    ))

    task_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return task_id


def get_user_tasks(user_id, include_completed=False):
    conn = get_connection()
    cursor = conn.cursor()

    if include_completed:
        cursor.execute("""
            SELECT * FROM tasks
            WHERE user_id = ?
            ORDER BY
                CASE WHEN due_date IS NULL THEN 1 ELSE 0 END,
                due_date ASC,
                created_at ASC
        """, (str(user_id),))
    else:
        cursor.execute("""
            SELECT * FROM tasks
            WHERE user_id = ? AND completed = 0
            ORDER BY
                CASE WHEN due_date IS NULL THEN 1 ELSE 0 END,
                due_date ASC,
                created_at ASC
        """, (str(user_id),))

    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def complete_task(task_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tasks
        SET completed = 1
        WHERE id = ? AND user_id = ?
    """, (task_id, str(user_id)))

    updated = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return updated


def delete_task(task_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM tasks
        WHERE id = ? AND user_id = ?
    """, (task_id, str(user_id)))

    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DB_PATH}")