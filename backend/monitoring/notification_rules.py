
from monitoring.config import (
    DEVELOPER_EMAIL,
    TECH_LEAD_EMAIL,
    DEVOPS_EMAIL,
    INCIDENT_MANAGER_EMAIL,
    TEAM_EMAILS
)


def get_recipients(severity):
    """
    Return recipients based on severity.
    """

    recipients = []

    if severity < 6:
        return recipients

    if severity == 6:
        recipients = [
            DEVELOPER_EMAIL
        ]

    elif severity == 7:
        recipients = [
            DEVELOPER_EMAIL,
            TECH_LEAD_EMAIL
        ]

    elif severity == 8:
        recipients = [
            DEVELOPER_EMAIL,
            TECH_LEAD_EMAIL,
            DEVOPS_EMAIL
        ]

    elif severity == 9:
        recipients = [
            DEVELOPER_EMAIL,
            TECH_LEAD_EMAIL,
            DEVOPS_EMAIL,
            *TEAM_EMAILS
        ]

    elif severity == 10:
        recipients = [
            DEVELOPER_EMAIL,
            TECH_LEAD_EMAIL,
            DEVOPS_EMAIL,
            *TEAM_EMAILS,
            INCIDENT_MANAGER_EMAIL
        ]

    # Remove empty values and duplicate addresses
    return list(dict.fromkeys(
        email.strip()
        for email in recipients
        if email and email.strip()
    ))
