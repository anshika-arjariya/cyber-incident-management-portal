# Cyber Incident Management & Digital Forensics Portal

A college ITCS Lab Project built entirely with Python using Streamlit, SQLite, Plotly, Werkzeug, Pandas, hashlib, and ReportLab.

## Features
- User registration/login with hashed passwords and Admin/User roles
- Incident reporting with calculated risk score and severity
- Search/filter incident management and admin-only workflow updates
- Evidence upload (PNG/JPG/PDF/TXT/EML), unique storage names and SHA-256 hashes
- Real integrity verification against the stored file
- Database-driven Plotly dashboard
- Authorized evidence downloads and real PDF incident reports
- SQLite constraints, foreign keys and parameterized queries

> This is designed for a local college demonstration. Streamlit `session_state` is convenient application-level state, not production-grade authentication/session infrastructure.

## Windows + VS Code: Setup

### 1. Install Python
Install Python 3.11 or newer from python.org and enable **Add Python to PATH** during installation.

### 2. Open the project
Extract this ZIP. In VS Code choose **File > Open Folder** and open `cyber_incident_portal`.

### 3. Open the VS Code terminal
Use **Terminal > New Terminal**. The prompt should be inside the project folder.

### 4. Create a virtual environment (recommended)
```powershell
python -m venv .venv
.venv\Scripts\activate
```
If `python` is not recognized, try `py` instead.

### 5. Install packages
```powershell
python -m pip install -r requirements.txt
```

### 6. Initialize the database
The app automatically creates `data/incidents.db` and its tables when it starts. You can also initialize it manually:
```powershell
python -c "from database import init_db; init_db(); print('Database ready')"
```

### 7. Create the administrator
```powershell
python create_admin.py
```
Enter a name, email, and password when prompted. Normal users cannot register themselves as admins.

### 8. Run the application
```powershell
streamlit run app.py
```
Streamlit normally opens the browser automatically. If it does not, open the Local URL shown in the terminal (commonly `http://localhost:8501`).

## Demonstration Walkthrough
1. Run `python create_admin.py` once, then start the app.
2. Register a normal user from the Register tab and log in.
3. Open **Report Incident**, enter incident information, set likelihood/impact, and submit. The risk score is calculated automatically.
4. Open **Manage Incidents** to search/filter records and download a PDF report.
5. Open **Digital Evidence**, choose one of your incidents, and upload a harmless TXT/PDF/image/EML file. The app stores the file and its SHA-256 hash.
6. Click **Verify Integrity**. The file is re-read and re-hashed; a match displays Verified.
7. Log out and log in as Admin. The Admin dashboard shows all incidents. Admin can update status through Reported → Under Investigation → Resolved → Closed and add resolution notes.
8. Download the incident PDF and verify that it contains real incident/evidence data from SQLite.

## Run Automated Tests
```powershell
python -m pytest -q
```
The tests cover risk calculation, hashing, database persistence, registration/login, and PDF generation. For UI features, use the demonstration walkthrough above for manual validation.

## File Guide
- `app.py` — Streamlit entry point, login/register UI, sidebar navigation and theme.
- `database.py` — SQLite connection, schema creation, query helpers and foreign-key setup.
- `auth.py` — registration, login, Werkzeug password hashing and Streamlit session helpers.
- `config.py` — project paths, allowed types, limits, categories and statuses.
- `create_admin.py` — terminal script for creating the initial Admin account.
- `modules/dashboard.py` — real database metrics, charts and recent incident table.
- `modules/incident_reporting.py` — incident reporting form and risk calculation.
- `modules/incident_management.py` — filtering, details, admin status workflow and PDF download.
- `modules/evidence_management.py` — upload, storage, metadata, download and integrity verification.
- `modules/risk_assessment.py` — risk score and severity rules.
- `modules/report_generator.py` — ReportLab PDF generation from SQLite data.
- `utils/hashing.py` — SHA-256 functions for bytes and files.
- `utils/security.py` — upload validation, safe evidence paths and authorization checks.
- `tests/` — automated tests.

## Security Notes for the Lab Demo
Evidence files are never executed by the application. File extensions and sizes are checked, storage filenames are generated with UUIDs, evidence access is tied to incident authorization, and SQL values use parameters. A production deployment would additionally require a hardened identity provider/session layer, CSRF/session protections, malware scanning, encrypted storage, stronger audit logging, server hardening, backups, HTTPS, and more granular authorization.
