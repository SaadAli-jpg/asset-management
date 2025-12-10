import bcrypt
from db import get_connection

def create_user(first_name, last_name, email, password, is_it_staff=False):
    conn = get_connection()
    cur = conn.cursor()

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    cur.execute("""
        INSERT INTO users (first_name, last_name, email, password_hash, is_it_staff)
        VALUES (?, ?, ?, ?, ?)
    """, (first_name, last_name, email, password_hash, int(is_it_staff)))
    conn.commit()
    conn.close()

def login(email, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = cur.fetchone()
    conn.close()

    if row is None:
        return None

    stored_hash = row["password_hash"]
    if bcrypt.checkpw(password.encode("utf-8"), stored_hash):
        return {
            "id": row["id"],
            "first_name": row["first_name"],
            "last_name": row["last_name"],
            "email": row["email"],
            "is_it_staff": bool(row["is_it_staff"])
        }
    return None
