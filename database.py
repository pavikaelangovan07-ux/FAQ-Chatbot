import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "chat_history.db"


def create_database():
    connection = sqlite3.connect(DB_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            category TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_message(question, answer, category):
    connection = sqlite3.connect(DB_PATH)

    connection.execute("""
        INSERT INTO chat_history (question, answer, category)
        VALUES (?, ?, ?)
    """, (question, answer, category))

    connection.commit()
    connection.close()


def get_history():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    records = connection.execute("""
        SELECT * FROM chat_history
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return [dict(record) for record in records]


def clear_history():
    connection = sqlite3.connect(DB_PATH)

    connection.execute("DELETE FROM chat_history")

    connection.commit()
    connection.close()