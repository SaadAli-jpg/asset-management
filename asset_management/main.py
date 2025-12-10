import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from db import init_db
from ui_views import LandingView, LoginView, SignupView
from main_window import MainWindow

class AssetManagerApp(ttk.Window):
    def __init__(self):
        super().__init__(themename="superhero")
        self.title("IT Asset Manager")
        self.geometry("1000x800")
        
        # Container to hold all views
        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.frames = {}
        
        # Initialize views that don't depend on user data
        for F in (LandingView, LoginView, SignupView):
            page_name = F.__name__
            frame = F(master=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.show_view("LandingView")

    def show_view(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()

    def login_success(self, user):
        # SINGLE WINDOW LOGIC:
        # Instead of destroying the container, we hide the auth views (or just raise the dashboard one).
        # Since Dashboard (MainWindow) depends on 'user', we create it dynamically.
        
        # Clear existing auth frames (optional, or just keep them in stack)
        # We will mount the Dashboard into the same container.
        
        # MainWindow signature is (parent, user). 
        # But we previously updated it to expect (parent, user), and inside it tries to find controller.
        # To be safe and cleaner, let's just rely on parent.master since we pass self.container (child of self).
        # MainWindow(parent=self.container, user=user) is correct.
        dashboard = MainWindow(parent=self.container, user=user)
        # We assign it to frames so we can track it, or just grid it immediately.
        self.frames["Dashboard"] = dashboard
        dashboard.grid(row=0, column=0, sticky="nsew")
        
        # Show it
        dashboard.tkraise()
        self.title(f"IT Asset Manager - Dashboard ({user['first_name']})")

    def logout(self):
        # Destroy the dashboard frame to clear state
        if "Dashboard" in self.frames:
            self.frames["Dashboard"].destroy()
            del self.frames["Dashboard"]
        
        self.title("IT Asset Manager")
        self.show_view("LandingView")

if __name__ == "__main__":
    init_db()
    app = AssetManagerApp()
    app.mainloop()
