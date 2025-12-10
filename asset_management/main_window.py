import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox

from services import (
    get_hardware_for_user, add_hardware, get_software_all, add_software,
    get_hardware_by_id, update_hardware, delete_hardware,
    get_departments, add_employee, get_employees
)
from vulns import get_high_critical_vulns

class MainWindow(ttk.Frame):
    def __init__(self, parent, user):
        super().__init__(parent)
        self.user = user
        # We don't set title/geometry here as we are a frame now.
        # title should be handled by the parent controller.

        top_frame = ttk.Frame(self, padding=10)
        top_frame.pack(fill="x")
        
        user_role = 'IT Staff' if user['is_it_staff'] else 'Regular User'
        ttk.Label(
            top_frame,
            text=f"Logged in as: {user['first_name']} ({user_role})",
            font=("Helvetica", 12, "bold"),
            bootstyle="inverse-secondary"
        ).pack(side="left", padx=10)

        # Logout calls a method on the controller if we passed it, or we trigger an event.
        # For simplicity, we can expect the parent has a 'logout' method or we pass controller.
        # Let's assume 'parent' or its master is the App.
        # Better: pass 'controller' explicitly like Views.
        self.controller = parent.master if hasattr(parent, 'master') else parent
        
        ttk.Button(top_frame, text="Logout", command=self.logout, bootstyle="danger-outline").pack(side="right", padx=10)

        self.setup_ui()

    def logout(self):
        # Call the logout method on the controller (AssetManagerApp)
        if hasattr(self.controller, 'logout'):
            self.controller.logout()
        else:
            # Fallback if controller not found (should not happen if wired correctly)
            messagebox.showerror("Error", "Logout failed: Controller not found.")

    def setup_ui(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.hardware_tab = ttk.Frame(self.notebook, padding=10)
        self.software_tab = ttk.Frame(self.notebook, padding=10)
        self.employees_tab = ttk.Frame(self.notebook, padding=10)
        self.departments_tab = ttk.Frame(self.notebook, padding=10)
        self.vuln_tab = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.hardware_tab, text="Hardware Assets")
        self.notebook.add(self.software_tab, text="Software Assets")
        self.notebook.add(self.employees_tab, text="Employees")
        self.notebook.add(self.departments_tab, text="Departments")

        if self.user["is_it_staff"]:
            self.notebook.add(self.vuln_tab, text="Vulnerability Check")

        self.build_hardware_tab()
        self.build_software_tab()
        self.build_employees_tab()
        self.build_departments_tab()
        if self.user["is_it_staff"]:
            self.build_vuln_tab()

    # ---------- Hardware Tab ----------

    def build_hardware_tab(self):
        frame = self.hardware_tab

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=(0, 10))

        ttk.Button(btn_frame, text="Refresh", command=self.load_hardware, bootstyle="info").pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Add Hardware", command=self.show_add_hardware, bootstyle="success").pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Edit Selected", command=self.show_edit_hardware, bootstyle="warning").pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_selected_hardware, bootstyle="danger").pack(side="left", padx=5)

        columns = ("id", "asset_tag", "system_name", "model", "manufacturer", "type", "ip_address", "purchase_date")
        self.hw_tree = ttk.Treeview(frame, columns=columns, show="headings", bootstyle="primary")
        for col in columns:
            self.hw_tree.heading(col, text=col)
            self.hw_tree.column(col, width=100)
        self.hw_tree.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.hw_tree.yview)
        self.hw_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        
        self.load_hardware()

    def load_hardware(self):
        for row in self.hw_tree.get_children():
            self.hw_tree.delete(row)

        rows = get_hardware_for_user(self.user)
        for r in rows:
            self.hw_tree.insert("", "end", values=(
                r["id"], r["asset_tag"], r["system_name"], r["model"],
                r["manufacturer"], r["type"], r["ip_address"], r["purchase_date"]
            ))

    def show_add_hardware(self):
        win = ttk.Toplevel(self)
        win.title("Add Hardware")
        win.geometry("500x600")

        labels = ["System Name", "Model", "Manufacturer", "Type", "IP Address", "Purchase Date (YYYY-MM-DD)", "Notes"]
        entries = []
        for label in labels:
            ttk.Label(win, text=label).pack(padx=20, pady=(10,0), anchor="w")
            e = ttk.Entry(win, width=50)
            e.pack(padx=20, pady=(5,0))
            entries.append(e)

        def save():
            system_name = entries[0].get().strip()
            if not system_name:
                messagebox.showerror("Error", "System Name is required.")
                return

            # Check if this user is a regular user and try to find their employee ID
            employee_id_to_use = None
            if not self.user["is_it_staff"]:
                # Try to find employee record for this user
                from services import get_employee_by_email
                emp = get_employee_by_email(self.user["email"])
                if emp:
                    employee_id_to_use = emp["id"]

            asset_tag = add_hardware(
                system_name=system_name,
                model=entries[1].get().strip(),
                manufacturer=entries[2].get().strip(),
                type_=entries[3].get().strip(),
                ip_address=entries[4].get().strip(),
                purchase_date=entries[5].get().strip(),
                notes=entries[6].get().strip(),
                employee_id=employee_id_to_use
            )
            messagebox.showinfo("Success", f"Hardware added with Asset Tag {asset_tag}")
            win.destroy()
            self.load_hardware()

        ttk.Button(win, text="Save Asset", command=save, bootstyle="success").pack(pady=20)

    def get_selected_hardware_id(self):
        selected = self.hw_tree.selection()
        if not selected:
            return None
        item = self.hw_tree.item(selected[0])
        return item["values"][0]

    def show_edit_hardware(self):
        hw_id = self.get_selected_hardware_id()
        if hw_id is None:
            messagebox.showerror("Error", "Please select a hardware row first.")
            return

        row = get_hardware_by_id(hw_id)
        if row is None:
            messagebox.showerror("Error", "Hardware not found.")
            return

        win = ttk.Toplevel(self)
        win.title("Edit Hardware")
        win.geometry("500x600")

        labels = ["System Name", "Model", "Manufacturer", "Type", "IP Address", "Purchase Date (YYYY-MM-DD)", "Notes"]
        values = [
            row["system_name"],
            row["model"] or "",
            row["manufacturer"] or "",
            row["type"] or "",
            row["ip_address"] or "",
            row["purchase_date"] or "",
            row["notes"] or "",
        ]

        entries = []
        for label, val in zip(labels, values):
            ttk.Label(win, text=label).pack(padx=20, pady=(10,0), anchor="w")
            e = ttk.Entry(win, width=50)
            e.insert(0, val)
            e.pack(padx=20, pady=(5,0))
            entries.append(e)

        def save():
            system_name = entries[0].get().strip()
            if not system_name:
                messagebox.showerror("Error", "System Name is required.")
                return

            update_hardware(
                id_=hw_id,
                system_name=system_name,
                model=entries[1].get().strip(),
                manufacturer=entries[2].get().strip(),
                type_=entries[3].get().strip(),
                ip_address=entries[4].get().strip(),
                purchase_date=entries[5].get().strip(),
                notes=entries[6].get().strip(),
                employee_id=row["employee_id"]
            )
            messagebox.showinfo("Success", "Hardware updated.")
            win.destroy()
            self.load_hardware()

        ttk.Button(win, text="Update Asset", command=save, bootstyle="warning").pack(pady=20)

    def delete_selected_hardware(self):
        hw_id = self.get_selected_hardware_id()
        if hw_id is None:
            messagebox.showerror("Error", "Please select a hardware row first.")
            return

        if messagebox.askyesno("Confirm", "Are you sure you want to delete this hardware asset?"):
            delete_hardware(hw_id)
            self.load_hardware()
            messagebox.showinfo("Deleted", "Hardware asset deleted.")

    # ---------- Software Tab ----------

    def build_software_tab(self):
        frame = self.software_tab

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=(0, 10))
        ttk.Button(btn_frame, text="Refresh", command=self.load_software, bootstyle="info").pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Add Software", command=self.show_add_software, bootstyle="success").pack(side="left", padx=5)

        columns = ("id", "asset_tag", "os_name", "version", "manufacturer")
        self.sw_tree = ttk.Treeview(frame, columns=columns, show="headings", bootstyle="primary")
        for col in columns:
            self.sw_tree.heading(col, text=col)
            self.sw_tree.column(col, width=150)
        self.sw_tree.pack(fill="both", expand=True)

        self.load_software()

    def load_software(self):
        for row in self.sw_tree.get_children():
            self.sw_tree.delete(row)

        rows = get_software_all()
        for r in rows:
            self.sw_tree.insert("", "end", values=(
                r["id"], r["asset_tag"], r["os_name"], r["version"], r["manufacturer"]
            ))

    def show_add_software(self):
        win = ttk.Toplevel(self)
        win.title("Add Software")
        win.geometry("400x350")

        labels = ["OS Name", "Version", "Manufacturer"]
        entries = []
        for label in labels:
            ttk.Label(win, text=label).pack(padx=20, pady=(10,0), anchor="w")
            e = ttk.Entry(win, width=40)
            e.pack(padx=20, pady=(5,0))
            entries.append(e)

        def save():
            os_name = entries[0].get().strip()
            if not os_name:
                messagebox.showerror("Error", "OS Name is required.")
                return
            asset_tag = add_software(
                os_name=os_name,
                version=entries[1].get().strip(),
                manufacturer=entries[2].get().strip()
            )
            messagebox.showinfo("Success", f"Software added with Asset Tag {asset_tag}")
            win.destroy()
            self.load_software()

        ttk.Button(win, text="Save Software", command=save, bootstyle="success").pack(pady=20)

    # ---------- Employees Tab ----------

    def build_employees_tab(self):
        frame = self.employees_tab

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=(0, 10))
        ttk.Button(btn_frame, text="Refresh", command=self.load_employees, bootstyle="info").pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Add Employee", command=self.show_add_employee, bootstyle="success").pack(side="left", padx=5)

        columns = ("id", "first_name", "last_name", "email", "department")
        self.emp_tree = ttk.Treeview(frame, columns=columns, show="headings", bootstyle="primary")
        for col in columns:
            self.emp_tree.heading(col, text=col)
            self.emp_tree.column(col, width=140)
        self.emp_tree.pack(fill="both", expand=True)

        self.load_employees()

    def load_employees(self):
        for row in self.emp_tree.get_children():
            self.emp_tree.delete(row)

        rows = get_employees()
        for r in rows:
            self.emp_tree.insert("", "end", values=(
                r["id"], r["first_name"], r["last_name"], r["email"], r["department"]
            ))

    def show_add_employee(self):
        win = ttk.Toplevel(self)
        win.title("Add Employee")
        win.geometry("400x400")

        ttk.Label(win, text="First Name").pack(padx=20, pady=(10,0), anchor="w")
        e_first = ttk.Entry(win, width=40)
        e_first.pack(padx=20, pady=(5,0))

        ttk.Label(win, text="Last Name").pack(padx=20, pady=(10,0), anchor="w")
        e_last = ttk.Entry(win, width=40)
        e_last.pack(padx=20, pady=(5,0))

        ttk.Label(win, text="Email").pack(padx=20, pady=(10,0), anchor="w")
        e_email = ttk.Entry(win, width=40)
        e_email.pack(padx=20, pady=(5,0))

        ttk.Label(win, text="Department").pack(padx=20, pady=(10,0), anchor="w")
        departments = get_departments()
        dept_names = [f"{d['id']} - {d['name']}" for d in departments]
        dept_var = ttk.StringVar(win)
        if dept_names:
            dept_var.set(dept_names[0])
        
        dept_menu = ttk.OptionMenu(win, dept_var, *dept_names)
        dept_menu.pack(padx=20, pady=(5,0), anchor="w")

        def save():
            first = e_first.get().strip()
            last = e_last.get().strip()
            email = e_email.get().strip()
            if not first or not last or not email:
                messagebox.showerror("Error", "All fields are required.")
                return
            try:
                dept_id = int(dept_var.get().split("-")[0].strip())
            except Exception:
                messagebox.showerror("Error", "Invalid department.")
                return

            try:
                add_employee(first, last, email, dept_id)
            except Exception as ex:
                messagebox.showerror("Error", f"Failed to add employee: {ex}")
                return

            messagebox.showinfo("Success", "Employee added.")
            win.destroy()
            self.load_employees()

        ttk.Button(win, text="Save Employee", command=save, bootstyle="success").pack(pady=20)

    # ---------- Departments Tab ----------

    def build_departments_tab(self):
        frame = self.departments_tab

        ttk.Label(frame, text="Departments (static, cannot edit/delete)", font=("Helvetica", 12, "bold")).pack(pady=10)

        columns = ("id", "name")
        self.dept_tree = ttk.Treeview(frame, columns=columns, show="headings", bootstyle="primary")
        for col in columns:
            self.dept_tree.heading(col, text=col)
            self.dept_tree.column(col, width=200)
        self.dept_tree.pack(fill="both", expand=True, padx=20, pady=10)

        self.load_departments()

    def load_departments(self):
        for row in self.dept_tree.get_children():
            self.dept_tree.delete(row)

        rows = get_departments()
        for r in rows:
            self.dept_tree.insert("", "end", values=(r["id"], r["name"]))

    # ---------- Vulnerability Tab (IT only) ----------

    def build_vuln_tab(self):
        frame = self.vuln_tab

        ttk.Label(frame, text="OS Name:").pack(pady=(10, 0), anchor="w")
        self.v_os_name = ttk.Entry(frame, width=50)
        self.v_os_name.pack(fill="x", pady=5)

        ttk.Label(frame, text="Version:").pack(pady=(10, 0), anchor="w")
        self.v_version = ttk.Entry(frame, width=50)
        self.v_version.pack(fill="x", pady=5)

        ttk.Button(frame, text="Scan for Vulnerabilities", command=self.check_vulns, bootstyle="danger").pack(pady=15)

        self.vuln_list = tk.Listbox(frame, width=100, height=20, font=("Consolas", 10))
        self.vuln_list.pack(fill="both", expand=True, padx=10, pady=10)

    def check_vulns(self):
        os_name = self.v_os_name.get().strip()
        version = self.v_version.get().strip()
        if not os_name or not version:
            messagebox.showerror("Error", "OS Name and Version are required.")
            return

        self.vuln_list.delete(0, tk.END)
        self.vuln_list.insert(tk.END, "Scanning...", "")
        
        # In a real app, this should be threaded
        try:
            vulns = get_high_critical_vulns(os_name, version)
            self.vuln_list.delete(0, tk.END)
            if not vulns:
                self.vuln_list.insert(tk.END, "No HIGH/CRITICAL vulnerabilities found.")
                return
            for v in vulns:
                self.vuln_list.insert(tk.END, f"[{v['severity']}] {v['cve_id']}: {v['description'][:120]}...")
        except Exception as ex:
            self.vuln_list.delete(0, tk.END)
            messagebox.showerror("Error", f"Failed to check vulnerabilities: {ex}")
