
import uuid
from datetime import datetime, timezone

from monitoring.severity_classifier import classify_severity
from monitoring.log_storage import save_log
from monitoring.cloud_logger import upload_log
from monitoring.email_notifier import send_severity_alert


# Expected severity, log level, message
TEST_EVENTS = [
    (1, "INFO", "User logged in successfully"),
    (2, "DEBUG", "Background task completed"),
    (3, "WARNING", "Minor application delay detected"),
    (4, "ERROR", "Unknown application error"),
    (5, "WARNING", "Repeated warning detected"),
    (6, "ERROR", "Database connection timeout"),
    (7, "ERROR", "Multiple failed requests detected"),
    (8, "ERROR", "Payment service down"),
    (9, "ERROR", "Multiple services failing"),
    (10, "ERROR", "Entire application unavailable")
]


def run_severity_pipeline_test():

    print("=" * 70)
    print("SENTINEL AI - CONTROLLED SEVERITY PIPELINE TEST")
    print("=" * 70)

    classification_passed = 0
    classification_failed = 0

    local_success = 0
    cloud_success = 0
    email_attempts = 0

    for expected, level, message in TEST_EVENTS:

        # Create test log
        log = {
            "log_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "service": "test-service",
            "level": level,
            "message": message
        }

        # Classify severity
        log["severity"] = classify_severity(log)

        print("\n" + "-" * 60)
        print(f"Message           : {message}")
        print(f"Log Level         : {level}")
        print(f"Expected Severity : {expected}")
        print(f"Actual Severity   : {log['severity']}")

        # Validate severity
        if log["severity"] == expected:
            print("Classification    : PASSED")
            classification_passed += 1
        else:
            print("Classification    : FAILED")
            classification_failed += 1

        # Save locally
        try:
            save_log(log)
            print("Local Storage     : SUCCESS")
            local_success += 1
        except Exception as error:
            print(f"Local Storage     : FAILED - {error}")

        # Upload to Supabase
        try:
            upload_log(log)
            print("Supabase Upload   : SUCCESS")
            cloud_success += 1
        except Exception as error:
            print(f"Supabase Upload   : FAILED - {error}")

        # Send severity-based email notification
        try:
            if log["severity"] >= 6:
                send_severity_alert(log)
                email_attempts += 1
                print("Email Alert       : ATTEMPTED")
            else:
                print("Email Alert       : NOT REQUIRED")
        except Exception as error:
            print(f"Email Alert       : FAILED - {error}")

    # Final test summary
    print("\n" + "=" * 70)
    print("SENTINEL AI - TEST SUMMARY")
    print("=" * 70)

    print(f"Total Test Cases       : {len(TEST_EVENTS)}")
    print(f"Classification Passed  : {classification_passed}")
    print(f"Classification Failed  : {classification_failed}")
    print(f"Local Storage Success  : {local_success}")
    print(f"Supabase Upload Success: {cloud_success}")
    print(f"Email Alert Attempts   : {email_attempts}")

    if classification_failed == 0:
        print("\nSEVERITY CLASSIFICATION: ALL TESTS PASSED")
    else:
        print("\nSEVERITY CLASSIFICATION: SOME TESTS FAILED")

    print("\nCONTROLLED PIPELINE TEST COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    run_severity_pipeline_test()
