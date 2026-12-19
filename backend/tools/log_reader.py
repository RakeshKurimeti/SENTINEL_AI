
import json
from pathlib import Path


def read_logs():
    # Locate the project root and sample log file
    project_root = Path(__file__).resolve().parents[2]
    log_file = project_root / "data" / "sample_logs.json"

    # Read JSON data
    with open(log_file, "r", encoding="utf-8") as file:
        logs = json.load(file)

    return logs


def filter_important_logs(logs):
    # Keep only errors and warnings
    important_logs = [
        log for log in logs
        if log["level"] in ["ERROR", "WARNING"]
    ]

    return important_logs
