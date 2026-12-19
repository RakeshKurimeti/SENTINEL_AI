
from monitoring.notification_rules import get_recipients

print("\nSENTINEL AI - NOTIFICATION RULE TEST")
print("-" * 60)

for severity in range(1, 11):
    recipients = get_recipients(severity)

    print(
        f"Severity {severity}: "
        f"{recipients if recipients else 'No email'}"
    )
