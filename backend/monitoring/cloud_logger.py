
import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

supabase = None


def initialize_supabase():
    global supabase

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError(
            "SUPABASE_URL or SUPABASE_KEY is missing from backend/.env"
        )

    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    return supabase


def upload_log(log):
    if supabase is None:
        initialize_supabase()

    record = {
        "log_id": log["log_id"],
        "timestamp": log["timestamp"],
        "service": log["service"],
        "level": log["level"],
        "message": log["message"],
        "severity": int(log["severity"])
    }

    response = supabase.table("sentinel_logs").upsert(
        record,
        on_conflict="log_id"
    ).execute()

    print(
        f"Cloud upload successful: {record['log_id']} "
        f"| Severity {record['severity']}"
    )

    return response


if __name__ == "__main__":
    initialize_supabase()
    print("Supabase client initialized successfully!")
