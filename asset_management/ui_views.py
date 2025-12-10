import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from auth import login, create_user

class View(ttk.Frame):
    def __init__(self, master, controller):
        super().__init__(master, padding=20)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        pass

class LandingView(View):
    def setup_ui(self):
        # Center content
        content = ttk.Frame(self)
        content.pack(expand=True)

        ttk.Label(content, text="IT Asset Manager", font=("Helvetica", 24, "bold"), bootstyle="primary").pack(pady=20)
        ttk.Label(content, text="Securely manage your hardware and software assets.", font=("Helvetica", 12)).pack(pady=(0, 40))

        ttk.Button(content, text="Login", command=lambda: self.controller.show_view("LoginView"), width=20, bootstyle="primary").pack(pady=10)
        ttk.Button(content, text="Sign Up", command=lambda: self.controller.show_view("SignupView"), width=20, bootstyle="secondary-outline").pack(pady=10)

class LoginView(View):
    def setup_ui(self):
        # Header with back button
        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 20))
        ttk.Button(header, text="← Back", command=lambda: self.controller.show_view("LandingView"), bootstyle="link").pack(side="left")

        # Content
        content = ttk.Frame(self)
        content.pack(expand=True)

        ttk.Label(content, text="Login", font=("Helvetica", 24, "bold")).pack(pady=20)

        self.email = ttk.StringVar()
        self.password = ttk.StringVar()

        ttk.Label(content, text="Email").pack(fill="x", anchor="w")
        ttk.Entry(content, textvariable=self.email, width=30).pack(fill="x", pady=(5, 15))

        ttk.Label(content, text="Password").pack(fill="x", anchor="w")
        ttk.Entry(content, textvariable=self.password, show="*", width=30).pack(fill="x", pady=(5, 20))

        ttk.Button(content, text="Sign In", command=self.handle_login, width=30, bootstyle="primary").pack(pady=10)
    
    def handle_login(self):
        email = self.email.get().strip()
        password = self.password.get().strip()
        if not email or not password:
            messagebox.showerror("Error", "Please enter valid credentials.")
            return

        user = login(email, password)
        if user:
            self.controller.login_success(user)
        else:
            messagebox.showerror("Error", "Invalid email or password.")

class SignupView(View):
    def setup_ui(self):
        # Header with back button
        header = ttk.Frame(self)
        header.pack(fill="x", pady=(0, 20))
        ttk.Button(header, text="← Back", command=lambda: self.controller.show_view("LandingView"), bootstyle="link").pack(side="left")

        # Content
        content = ttk.Frame(self)
        content.pack(expand=True)

        ttk.Label(content, text="Create Account", font=("Helvetica", 24, "bold")).pack(pady=20)

        self.first_name = ttk.StringVar()
        self.last_name = ttk.StringVar()
        self.email = ttk.StringVar()
        self.password = ttk.StringVar()
        self.role_var = ttk.StringVar(value="Regular User")

        # Grid layout for names
        name_frame = ttk.Frame(content)
        name_frame.pack(fill="x", pady=(0, 15))
        
        ttk.Label(name_frame, text="First Name").grid(row=0, column=0, sticky="w", padx=(0,5))
        ttk.Entry(name_frame, textvariable=self.first_name, width=14).grid(row=1, column=0, sticky="w", padx=(0,5))
        
        ttk.Label(name_frame, text="Last Name").grid(row=0, column=1, sticky="w", padx=(5,0))
        ttk.Entry(name_frame, textvariable=self.last_name, width=14).grid(row=1, column=1, sticky="w", padx=(5,0))

        ttk.Label(content, text="Email").pack(fill="x", anchor="w")
        ttk.Entry(content, textvariable=self.email, width=30).pack(fill="x", pady=(5, 15))

        ttk.Label(content, text="Password").pack(fill="x", anchor="w")
        ttk.Entry(content, textvariable=self.password, show="*", width=30).pack(fill="x", pady=(5, 20))

        # Role Selection - DEBUG: Printing to console to verify execution
        print("DEBUG: Building Role Selection UI")
        ttk.Label(content, text="Select Role", bootstyle="warning").pack(fill="x", anchor="w", pady=(10, 0))
        role_frame = ttk.Frame(content)
        role_frame.pack(fill="x", pady=(5, 20))
        
        ttk.Radiobutton(role_frame, text="Regular User", variable=self.role_var, value="Regular User").pack(side="left", padx=(0, 10))
        ttk.Radiobutton(role_frame, text="Admin/IT Staff", variable=self.role_var, value="Admin").pack(side="left")

        ttk.Button(content, text="Sign Up", command=self.handle_signup, width=30, bootstyle="success").pack(pady=10)

    def handle_signup(self):
        first = self.first_name.get().strip()
        last = self.last_name.get().strip()
        email = self.email.get().strip()
        pwd = self.password.get().strip()
        role = self.role_var.get()

        if not all([first, last, email, pwd]):
            messagebox.showerror("Error", "All fields are required.")
            return

        is_admin = (role == "Admin")

        try:
            # Check if email exists (simple check via try/catch on unique constraint or manual check)
            # For simplicity, relying on db error or we could check first.
            create_user(first, last, email, pwd, is_it_staff=is_admin)
            messagebox.showinfo("Success", "Account created! Please login.")
            self.controller.show_view("LoginView")
        except Exception as e:
            # In a real app we'd parse the error to see if it's "UNIQUE constraint failed"
            messagebox.showerror("Error", f"Failed to create account. Email might be taken.\n{e}")
