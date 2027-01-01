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
    CREATE TABLE IF NOT EXISTS projects(
        id INTEGER PRIMARY KEY, title TEXT, funding_agency TEXT,
        sanctioned_amount REAL, owner TEXT, status TEXT DEFAULT 'ongoing');
    CREATE TABLE IF NOT EXISTS consultancies(
        id INTEGER PRIMARY KEY, title TEXT, client_name TEXT,
        fee REAL, owner TEXT, status TEXT DEFAULT 'ongoing');
            CREATE TABLE IF NOT EXISTS publications(
        id INTEGER PRIMARY KEY, title TEXT, journal TEXT,
        year INTEGER, owner TEXT);
    """)
    conn.close()