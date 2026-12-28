from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "incidents.db"
EVIDENCE_DIR = BASE_DIR / "storage" / "evidence"

ALLOWED_EVIDENCE_EXTENSIONS = {"png", "jpg", "jpeg", "pdf", "txt", "eml"}
MAX_EVIDENCE_SIZE_MB = 10
MAX_EVIDENCE_SIZE_BYTES = MAX_EVIDENCE_SIZE_MB * 1024 * 1024

INCIDENT_TYPES = [
    "Phishing", "Malware", "Ransomware", "Unauthorized Access",
    "Data Breach", "DDoS", "Other"
]
INCIDENT_STATUSES = ["Reported", "Under Investigation", "Resolved", "Closed"]
SEVERITIES = ["Low", "Medium", "High", "Critical"]

APP_TITLE = "Cyber Incident Management & Digital Forensics Portal"
