
from monitoring.severity_classifier import classify_severity

test_cases = [
    ("INFO", "User logged in successfully", 1),
    ("WARNING", "Minor delay detected", 3),
    ("ERROR", "Unknown application error", 4),
    ("WARNING", "Repeated warning detected", 5),
    ("ERROR", "Database connection timeout", 6),
    ("ERROR", "Multiple failed requests", 7),
    ("ERROR", "Payment service down", 8),
    ("ERROR", "Multiple services failing", 9),
    ("ERROR", "Entire application unavailable", 10),
]

print("\nSENTINEL AI - SEVERITY TEST")
print("-" * 55)

for level, message, expected in test_cases:
    event = {
        "level": level,
        "service": "test-service",
        "message": message
    }

    actual = classify_severity(event)
    status = "PASS" if actual == expected else "FAIL"

    print(
        f"Expected: {expected} | "
        f"Actual: {actual} | "
        f"{status} | {message}"
    )
