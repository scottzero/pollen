import sqlite3

DB_NAME = "pollen.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            lat REAL NOT NULL,
            lng REAL NOT NULL,
            color TEXT NOT NULL,
            drift_dx REAL NOT NULL,
            drift_dy REAL NOT NULL,
            reply_count INTEGER DEFAULT 0,
            parent_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP NOT NULL
        )
    """)
    conn.commit()
    conn.close()