# IT Asset Management System
A comprehensive desktop application designed to streamline the management of IT hardware and software assets within an organization. Built with Python and Ttkbootstrap for a modern, responsive user interface.

## 🚀 Features
- **User Authentication**: Secure Sign-Up and Login functionality with bcrypt password hashing.
- **Role-Based Access Control**:
    - **Admins/IT Staff**: Full access to asset management and vulnerability scanning.
    - **Regular Users**: View-only access to assigned assets.
- **Hardware Management**: Track computers, servers, and devices (add, edit, delete, assign to employees).
- **Software Management**: Catalog software licenses and link them to hardware (coming soon).
- **Employee Management**: Manage employee records and departments.
- **Vulnerability Scanning**: Integrated NVD API check for identifying high/critical vulnerabilities in OS versions.
- **Modern UI**: "Superhero" dark theme with a responsive single-window design.

## 🛠️ Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/asset-management.git
    cd asset-management
    ```

2.  **Set up a Virtual Environment** (Recommended):
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\Activate
    # Mac/Linux
    source .venv/bin/activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## 🔧 Usage

1.  **Initialize Database & Run**:
    ```bash
    python main.py
    ```
    *The database (`itassets.db`) is automatically initialized on the first run.*

2.  **First Time Setup**:
    - Click **"Sign Up"** on the landing page to create your first account.
    - Alternatively, use the included script to generate a default Admin:
      ```bash
      python create_admin.py
      ```
      *(Default: `admin@example.com` / `Admin123!`)*

3.  **Vulnerability Scanner**:
    - Log in as an IT Staff member.
    - Navigate to the **"Vulnerability Check"** tab.
    - Enter an OS name (e.g., "Windows 10") and version to scan for CVEs.

## 📂 Project Structure
- `main.py`: Entry point and App Controller (Navigation).
- `main_window.py`: Dashboard logic (Hardware/Software tabs).
- `ui_views.py`: Authentication Views (Landing, Login, Signup).
- `services.py`: Database logic and asset CRUD operations.
- `vulns.py`: NVD API integration for security checks.
- `db.py`: Database connection and schema initialization.
- `auth.py`: Authentication logic.
