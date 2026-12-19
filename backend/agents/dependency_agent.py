
from datetime import datetime, timezone

from tools.log_reader import read_logs


def investigate_dependencies():
    """
    Dependency Investigation Agent.

    Identifies possible service dependencies and cascading
    failures using application log evidence.

    This version does not connect to a service registry
    or distributed tracing platform.
    """

    logs = read_logs()

    result = {
        "agent": "Dependency Investigation Agent",
        "investigation_scope": "Application logs only",
        "services_detected": [],
        "dependency_relationships": [],
        "dependency_failures": [],
        "possible_cascading_failures": [],
        "recommendations": []
    }

    # Identify services from logs
    services = set()

    for log in logs:
        service = log.get("service")

        if service:
            services.add(service)

    result["services_detected"] = sorted(services)

    # Identify service-to-service relationships
    # using messages that mention another service.
    for log in logs:
        source_service = log.get("service", "")
        message = log.get("message", "")
        message_lower = message.lower()
        level = log.get("level", "").upper()

        for target_service in services:
            if target_service == source_service:
                continue

            if target_service.lower() in message_lower:
                relationship = {
                    "source_service": source_service,
                    "target_service": target_service,
                    "evidence": message
                }

                if relationship not in result["dependency_relationships"]:
                    result["dependency_relationships"].append(
                        relationship
                    )

        # Identify possible dependency failures
        if level in ["ERROR", "CRITICAL"]:
            if any(
                keyword in message_lower
                for keyword in [
                    "timeout",
                    "connection failed",
                    "unavailable",
                    "service unavailable",
                    "request failed"
                ]
            ):
                result["dependency_failures"].append({
                    "service": source_service,
                    "level": level,
                    "evidence": message
                })

    # Detect a possible cascading failure:
    # one service fails and another service reports a related failure.
    failed_services = {
        item["service"]
        for item in result["dependency_failures"]
    }

    for log in logs:
        service = log.get("service", "")
        message_lower = log.get("message", "").lower()
        level = log.get("level", "").upper()

        if (
            level in ["ERROR", "CRITICAL"]
            and service not in failed_services
            and any(
                keyword in message_lower
                for keyword in [
                    "processing failed",
                    "request failed",
                    "operation failed"
                ]
            )
        ):
            result["possible_cascading_failures"].append({
                "affected_service": service,
                "possible_upstream_services": sorted(failed_services),
                "evidence": log.get("message")
            })

    # Generate recommendations
    if result["dependency_failures"]:
        result["recommendations"].extend([
            "Investigate the failed service dependencies.",
            "Check service-to-service connectivity and response times.",
            "Review timeout and retry configurations.",
            "Consider circuit breakers to prevent cascading failures."
        ])

    if result["possible_cascading_failures"]:
        result["recommendations"].append(
            "Trace the failure across dependent services to identify "
            "the original source of the incident."
        )

    if not result["dependency_failures"]:
        result["recommendations"].append(
            "No dependency failures were detected in the available logs."
        )

    result["investigation_time"] = datetime.now(
        timezone.utc
    ).isoformat()

    return result
