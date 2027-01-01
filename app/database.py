import sqlite3

DB = "rdc.db"

def get_db():
    conn = sqlite3.connect(DB, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    conn = sqlite3.connect(DB)
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users(
        username TEXT PRIMARY KEY, salt TEXT, password TEXT, role TEXT);
    CREATE TABLE IF NOT EXISTS proposals(
        id INTEGER PRIMARY KEY, title TEXT, amount REAL,
        owner TEXT, status TEXT DEFAULT 'pending');
    """)
    conn.close()