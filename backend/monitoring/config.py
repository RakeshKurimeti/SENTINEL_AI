
import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BACKEND_DIR / "logs"

LOG_INTERVAL_SECONDS = 10
LOG_FILE_PREFIX = "sentinel"

# Load environment variables from backend/.env
load_dotenv(BACKEND_DIR / ".env")

# Gmail SMTP settings
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))

SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_APP_PASSWORD = os.getenv("SENDER_APP_PASSWORD")

TEST_RECIPIENT = os.getenv("TEST_RECIPIENT")


# Team notification recipients
DEVELOPER_EMAIL = os.getenv("DEVELOPER_EMAIL")
TECH_LEAD_EMAIL = os.getenv("TECH_LEAD_EMAIL")
DEVOPS_EMAIL = os.getenv("DEVOPS_EMAIL")
INCIDENT_MANAGER_EMAIL = os.getenv("INCIDENT_MANAGER_EMAIL")

TEAM_EMAILS = [
    email.strip()
    for email in os.getenv("TEAM_EMAILS", "").split(",")
    if email.strip()
]
