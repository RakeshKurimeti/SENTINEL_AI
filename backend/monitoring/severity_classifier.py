
def classify_severity(event):
    """
    Assign severity from 1 to 10 based on event characteristics.
    """

    message = event["message"].lower()
    level = event["level"].upper()

    # Severity 10: Complete application outage
    if any(word in message for word in [
        "entire application unavailable",
        "complete system outage",
        "all services down"
    ]):
        return 10

    # Severity 9: Multiple services affected
    if any(word in message for word in [
        "multiple services failing",
        "system-wide failure",
        "critical infrastructure failure"
    ]):
        return 9

    # Severity 8: Critical service unavailable
    if any(word in message for word in [
        "service unavailable",
        "payment service down",
        "database unavailable"
    ]):
        return 8

    # Severity 7: Major failures
    if any(word in message for word in [
        "multiple failed requests",
        "connection pool exhausted",
        "service failure"
    ]):
        return 7

    # Severity 6: High severity failures
    if any(word in message for word in [
        "database connection timeout",
        "connection timeout",
        "authentication failure"
    ]):
        return 6

    # Severity 3: Minor delay
    if "delay" in message or "slow" in message:
        return 3

    # Severity 5: General warning
    if level == "WARNING":
        return 5

    # Severity 4: General error
    if level == "ERROR":
        return 4

    # Severity 1: Normal information
    if level == "INFO":
        return 1

    return 2
