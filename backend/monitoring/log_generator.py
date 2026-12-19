
import random
import time
import uuid

from datetime import datetime, timezone

from monitoring.config import LOG_INTERVAL_SECONDS
from monitoring.severity_classifier import classify_severity
from monitoring.log_storage import save_log
from monitoring.email_notifier import send_severity_alert
from monitoring.cloud_logger import upload_log


NORMAL_EVENTS = [
    {
        "service": "user-service",
        "level": "INFO",
        "message": "User logged in successfully"
    },
    {
        "service": "product-service",
        "level": "INFO",
        "message": "Product catalogue fetched successfully"
    },
    {
        "service": "cart-service",
        "level": "INFO",
        "message": "Product added to shopping cart"
    },
    {
        "service": "order-service",
        "level": "INFO",
        "message": "Order created successfully"
    },
    {
        "service": "payment-service",
        "level": "ERROR",
        "message": "Database connection timeout"
    },
    {
        "service": "database",
        "level": "WARNING",
        "message": "Database response latency increased"
    },
    {
        "service": "api-gateway",
        "level": "INFO",
        "message": "Incoming API request processed"
    }
]


def generate_log():
    event = random.choice(NORMAL_EVENTS)

    log = {
        "log_id": str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": event["service"],
        "level": event["level"],
        "message": event["message"]
    }

    log["severity"] = classify_severity(log)

    return log


def run_log_generator():
    print("=" * 55)
    print("SENTINEL AI - AUTOMATED LOG GENERATOR")
    print("=" * 55)
    print(f"Interval: {LOG_INTERVAL_SECONDS} seconds")
    print("Local Storage: ENABLED")
    print("Supabase Cloud Upload: ENABLED")
    print("Email Notifications: ENABLED")
    print("Press CTRL+C to stop.")
    print("=" * 55)

    try:
        while True:
            log = generate_log()

            # 1. Save log locally
            try:
                log_file = save_log(log)
                print(f"LOCAL STORAGE SUCCESS: {log_file}")
            except Exception as error:
                print(f"LOCAL STORAGE FAILED: {error}")
                log_file = None

            # 2. Upload log to Supabase
            try:
                upload_log(log)
            except Exception as error:
                print(f"CLOUD UPLOAD FAILED: {error}")
                print("Continuing with log generation.")

            # 3. Send severity-based email notification
            try:
                send_severity_alert(log)
            except Exception as error:
                print(f"EMAIL NOTIFICATION FAILED: {error}")
                print("Continuing with log generation.")

            # 4. Display generated log
            print("-" * 55)
            print(
                f"[{log['level']}] "
                f"[Severity: {log['severity']}/10] "
                f"[{log['service']}] "
                f"{log['message']}"
            )
            print("-" * 55)

            time.sleep(LOG_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\nSENTINEL AI log generator stopped.")


if __name__ == "__main__":
    run_log_generator()
