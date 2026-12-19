
import smtplib
from email.message import EmailMessage

from monitoring.config import (
    SMTP_SERVER,
    SMTP_PORT,
    SENDER_EMAIL,
    SENDER_APP_PASSWORD,
    TEST_RECIPIENT
)


def send_test_email():
    if not all([
        SENDER_EMAIL,
        SENDER_APP_PASSWORD,
        TEST_RECIPIENT
    ]):
        raise ValueError("Missing Gmail SMTP configuration in .env")

    message = EmailMessage()

    message["Subject"] = "SENTINEL AI - Email Integration Test"
    message["From"] = SENDER_EMAIL
    message["To"] = TEST_RECIPIENT

    message.set_content("""
Hello!

This is a test email from SENTINEL AI.

Gmail SMTP integration is working successfully.

System: SENTINEL AI
Module: Email Notification System
Status: SUCCESS

Regards,
SENTINEL AI Monitoring System
""")

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=20) as server:
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        server.send_message(message)

    print("Test email sent successfully!")
    print(f"Recipient: {TEST_RECIPIENT}")


if __name__ == "__main__":
    send_test_email()


import smtplib
import time

from email.message import EmailMessage

from monitoring.config import (
    SMTP_SERVER,
    SMTP_PORT,
    SENDER_EMAIL,
    SENDER_APP_PASSWORD,
    TEST_RECIPIENT
)

from monitoring.notification_rules import get_recipients


# Prevent repeated alerts for the same service and message.
ALERT_COOLDOWN_SECONDS = 300
_last_alert_times = {}


def send_email(subject, body, recipients):
    if not SENDER_EMAIL or not SENDER_APP_PASSWORD:
        raise ValueError("Gmail credentials are missing in .env")

    if not recipients:
        return False

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = SENDER_EMAIL
    message["To"] = ", ".join(recipients)
    message.set_content(body)

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=30) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()

        server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        server.send_message(message)

    return True


def send_test_email():
    if not TEST_RECIPIENT:
        raise ValueError("TEST_RECIPIENT is missing in .env")

    send_email(
        "SENTINEL AI - Email Integration Test",
        "Congratulations!\n\n"
        "Your SENTINEL AI Gmail integration is working successfully.",
        [TEST_RECIPIENT]
    )

    print("Test email sent successfully!")
    print(f"Recipient: {TEST_RECIPIENT}")


def send_severity_alert(log):
    severity = int(log["severity"])

    if severity < 6:
        print(f"Severity {severity}: No email required.")
        return False

    recipients = get_recipients(severity)

    if not recipients:
        print(
            f"Severity {severity}: No recipient configured. "
            "Email not sent."
        )
        return False

    alert_key = (
        log.get("service", "unknown"),
        log.get("message", "unknown")
    )

    current_time = time.monotonic()
    previous_time = _last_alert_times.get(alert_key)

    if (
        previous_time is not None
        and current_time - previous_time < ALERT_COOLDOWN_SECONDS
    ):
        print("Duplicate alert suppressed by cooldown.")
        return False

    subject = (
        f"[SENTINEL AI] Severity {severity}/10 - "
        f"{log.get('service', 'Unknown Service')}"
    )

    body = f"""
SENTINEL AI - INCIDENT ALERT

Severity: {severity}/10
Service: {log.get('service')}
Log Level: {log.get('level')}
Timestamp: {log.get('timestamp')}
Log ID: {log.get('log_id')}

Message:
{log.get('message')}

This alert was generated automatically by SENTINEL AI.
"""

    sent = send_email(subject, body, recipients)

    if sent:
        _last_alert_times[alert_key] = current_time
        print(f"Severity {severity} email sent successfully.")
        print(f"Recipients: {', '.join(recipients)}")

    return sent


if __name__ == "__main__":
    send_test_email()
