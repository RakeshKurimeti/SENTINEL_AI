
from datetime import datetime, timezone


def investigate_database():
    """
    Database Investigation Agent.

    Investigates database-related errors found in application logs.
    This initial version uses log evidence and does not connect
    directly to a production database.
    """

    # Sample database investigation evidence.
    # Later, this will be replaced with real database metrics.
    database_findings = {
        "database_status": "UNKNOWN",
        "connection_timeout_detected": False,
        "connection_retry_detected": False,
        "affected_services": [],
        "evidence": [],
        "possible_causes": [],
        "recommendations": []
    }

    # Read application logs
    from tools.log_reader import read_logs

    logs = read_logs()

    for log in logs:
        service = log.get("service", "")
        level = log.get("level", "")
        message = log.get("message", "").lower()

        if "database" in message or "connection" in message:
            database_findings["evidence"].append({
                "service": service,
                "level": level,
                "message": log.get("message")
            })

        if "database connection timeout" in message:
            database_findings["connection_timeout_detected"] = True
            database_findings["affected_services"].append(service)

        if "retrying database connection" in message:
            database_findings["connection_retry_detected"] = True

    # Determine investigation status
    if database_findings["connection_timeout_detected"]:
        database_findings["database_status"] = "POSSIBLE ISSUE DETECTED"

        database_findings["possible_causes"] = [
            "Database connection pool exhaustion",
            "Network latency between application and database",
            "Database resource exhaustion",
            "Database restart or failover"
        ]

        database_findings["recommendations"] = [
            "Inspect database CPU and memory utilization.",
            "Check active database connections.",
            "Review connection pool configuration.",
            "Inspect database server logs around the incident time.",
            "Check network latency between application and database."
        ]

    else:
        database_findings["database_status"] = "NO DATABASE ERROR FOUND IN AVAILABLE LOGS"

    database_findings["investigation_time"] = datetime.now(
        timezone.utc
    ).isoformat()

    return database_findings
