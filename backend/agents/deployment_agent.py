
from datetime import datetime, timezone

from tools.log_reader import read_logs


def investigate_deployment():
    """
    Deployment Investigation Agent.

    Identifies deployment-related evidence from application logs.
    This version does not connect to a CI/CD platform.
    """

    findings = {
        "agent": "Deployment Investigation Agent",
        "deployment_status": "UNKNOWN",
        "deployment_errors_detected": False,
        "affected_services": [],
        "evidence": [],
        "possible_causes": [],
        "recommendations": []
    }

    logs = read_logs()

    deployment_keywords = [
        "deployment",
        "deploy",
        "release",
        "rollback",
        "version",
        "startup",
        "build",
        "container"
    ]

    error_keywords = [
        "failed",
        "failure",
        "error",
        "crash",
        "unhealthy",
        "rejected"
    ]

    for log in logs:
        service = log.get("service", "")
        level = log.get("level", "").upper()
        message = log.get("message", "")
        message_lower = message.lower()

        is_deployment_related = any(
            keyword in message_lower
            for keyword in deployment_keywords
        )

        has_error = (
            level in ["ERROR", "CRITICAL"]
            or any(keyword in message_lower for keyword in error_keywords)
        )

        if is_deployment_related:
            findings["evidence"].append({
                "service": service,
                "level": level,
                "message": message
            })

            if has_error:
                findings["deployment_errors_detected"] = True

                if service not in findings["affected_services"]:
                    findings["affected_services"].append(service)

    if findings["deployment_errors_detected"]:
        findings["deployment_status"] = "POSSIBLE DEPLOYMENT ISSUE"

        findings["possible_causes"] = [
            "Application startup failure after deployment",
            "Incorrect application configuration",
            "Incompatible application version",
            "Container or build failure",
            "Incomplete deployment or release process"
        ]

        findings["recommendations"] = [
            "Inspect deployment and application startup logs.",
            "Compare the current release with the previous stable version.",
            "Verify environment variables and configuration.",
            "Check build and container health.",
            "Consider rollback to the last stable version if a deployment failure is confirmed."
        ]

    elif findings["evidence"]:
        findings["deployment_status"] = (
            "DEPLOYMENT EVENTS FOUND - NO ERRORS DETECTED"
        )

    else:
        findings["deployment_status"] = (
            "NO DEPLOYMENT EVIDENCE FOUND IN AVAILABLE LOGS"
        )

    findings["investigation_scope"] = (
        "Application logs only; no CI/CD platform connected"
    )

    findings["investigation_time"] = datetime.now(
        timezone.utc
    ).isoformat()

    return findings
