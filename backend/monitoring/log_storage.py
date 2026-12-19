
import json
from datetime import datetime
from threading import Lock

from monitoring.config import LOG_DIR, LOG_FILE_PREFIX

_storage_lock = Lock()


def save_log(log):
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    date_string = datetime.now().strftime("%Y-%m-%d")
    log_file = LOG_DIR / f"{LOG_FILE_PREFIX}_{date_string}.log"

    with _storage_lock:
        with open(log_file, "a", encoding="utf-8") as file:
            file.write(json.dumps(log) + "\n")

    return log_file
