
import uuid
from datetime import datetime, timezone

from monitoring.cloud_logger import upload_log

test_log = {
    "log_id": str(uuid.uuid4()),
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "service": "payment-service",
    "level": "ERROR",
    "message": "Test database connection timeout",
    "severity": 6
}

try:
    upload_log(test_log)
    print("\nSUCCESS: Test log uploaded to Supabase!")
except Exception as error:
    print("\nFAILED: Could not upload test log.")
    print("Error:", error)
