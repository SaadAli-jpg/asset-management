from datetime import datetime
from db import get_connection

def generate_next_asset_tag(prefix, table):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"SELECT asset_tag FROM {table} ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    conn.close()

    if row is None:
        return f"{prefix}-0001"

    last = row["asset_tag"]
    parts = last.split("-")
    num = int(parts[1])
    num += 1
    return f"{prefix}-{num:04d}"

# ---------- Hardware ----------

def add_hardware(system_name, model, manufacturer, type_, ip_address,
                 purchase_date, notes, employee_id):
    asset_tag = generate_next_asset_tag("HW", "hardware_assets")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO hardware_assets
            (asset_tag, system_name, model, manufacturer, type, ip_address,
             purchase_date, notes, employee_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (asset_tag, system_name, model, manufacturer, type_, ip_address,
          purchase_date, notes, employee_id))
    conn.commit()
    conn.close()
    return asset_tag

def get_hardware_for_user(user):
    conn = get_connection()
    cur = conn.cursor()

    if user["is_it_staff"]:
        cur.execute("SELECT * FROM hardware_assets")
    else:
        cur.execute("""
            SELECT ha.* FROM hardware_assets ha
            JOIN employees e ON ha.employee_id = e.id
            JOIN users u ON e.email = u.email
            WHERE u.id = ?
        """, (user["id"],))

    rows = cur.fetchall()
    conn.close()
    return rows

def get_hardware_by_id(id_):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM hardware_assets WHERE id = ?", (id_,))
    row = cur.fetchone()
    conn.close()
    return row

def update_hardware(id_, system_name, model, manufacturer, type_, ip_address,
                    purchase_date, notes, employee_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE hardware_assets
        SET system_name = ?, model = ?, manufacturer = ?, type = ?,
            ip_address = ?, purchase_date = ?, notes = ?, employee_id = ?
        WHERE id = ?
    """, (system_name, model, manufacturer, type_, ip_address, purchase_date,
          notes, employee_id, id_))
    conn.commit()
    conn.close()

def delete_hardware(id_):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM hardware_assets WHERE id = ?", (id_,))
    conn.commit()
    conn.close()

# ---------- Software ----------

def add_software(os_name, version, manufacturer):
    asset_tag = generate_next_asset_tag("SW", "software_assets")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO software_assets (asset_tag, os_name, version, manufacturer)
        VALUES (?, ?, ?, ?)
    """, (asset_tag, os_name, version, manufacturer))
    conn.commit()
    conn.close()
    return asset_tag

def get_software_all():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM software_assets")
    rows = cur.fetchall()
    conn.close()
    return rows

def link_software_to_hardware(hardware_id, software_id):
    conn = get_connection()
    cur = conn.cursor()
    linked_on = datetime.now().isoformat(timespec="seconds")
    cur.execute("""
        INSERT INTO hardware_software_links (hardware_id, software_id, linked_on)
        VALUES (?, ?, ?)
    """, (hardware_id, software_id, linked_on))
    conn.commit()
    conn.close()

# ---------- Departments ----------

def get_departments():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM departments ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    return rows

# ---------- Employees ----------

def add_employee(first_name, last_name, email, department_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO employees (first_name, last_name, email, department_id)
        VALUES (?, ?, ?, ?)
    """, (first_name, last_name, email, department_id))
    conn.commit()
    conn.close()

def get_employees():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT e.id, e.first_name, e.last_name, e.email, d.name AS department
        FROM employees e
        JOIN departments d ON e.department_id = d.id
        ORDER BY e.id
    """)
    rows = cur.fetchall()
    conn.close()
    return rows

def get_employee_by_email(email):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM employees WHERE email = ?", (email,))
    row = cur.fetchone()
    conn.close()
    return row
