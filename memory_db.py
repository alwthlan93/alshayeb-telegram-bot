import sqlite3

DB_NAME = "sawalif_memory.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT,
            role TEXT,
            message TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_message(user_name: str, role: str, message: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_history (user_name, role, message) VALUES (?, ?, ?)",
        (user_name.strip(), role, message)
    )
    conn.commit()
    conn.close()

def get_recent_chat(user_name: str, limit: int = 15):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT role, message FROM chat_history WHERE user_name = ? ORDER BY id DESC LIMIT ?",
        (user_name.strip(), limit)
    )
    rows = cursor.fetchall()
    conn.close()
    rows.reverse()
    return rows
