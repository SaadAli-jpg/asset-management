import sqlite3
from pathlib import Path

DB_FILE = "itassets.db"

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    first_time = not Path(DB_FILE).exists()
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash BLOB NOT NULL,
        is_it_staff INTEGER NOT NULL DEFAULT 0
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS departments (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        department_id INTEGER NOT NULL,
        user_id INTEGER,
        FOREIGN KEY(department_id) REFERENCES departments(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS hardware_assets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_tag TEXT NOT NULL UNIQUE,
        system_name TEXT NOT NULL,
        model TEXT,
        manufacturer TEXT,
        type TEXT,
        ip_address TEXT,
        purchase_date TEXT,
        notes TEXT,
        employee_id INTEGER,
        FOREIGN KEY(employee_id) REFERENCES employees(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS software_assets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_tag TEXT NOT NULL UNIQUE,
        os_name TEXT NOT NULL,
        version TEXT,
        manufacturer TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS hardware_software_links (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        hardware_id INTEGER NOT NULL,
        software_id INTEGER NOT NULL,
        linked_on TEXT NOT NULL,
        FOREIGN KEY(hardware_id) REFERENCES hardware_assets(id),
        FOREIGN KEY(software_id) REFERENCES software_assets(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        user_id INTEGER,
        action TEXT NOT NULL,
        details TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    if first_time:
        departments = [
            (1, "Finance"),
            (2, "HR"),
            (3, "Operations"),
            (4, "Sales"),
            (5, "IT")
        ]
        cur.executemany("INSERT INTO departments (id, name) VALUES (?, ?)", departments)
        conn.commit()

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
