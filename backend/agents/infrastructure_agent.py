
import os
import platform
from datetime import datetime, timezone

import psutil


def investigate_infrastructure():
    """
    Infrastructure Agent:
    Collects CPU, memory, disk and uptime metrics
    from the local machine running this application.
    """

    # Collect system metrics
    cpu_usage = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory()

    system_drive = os.environ.get("SystemDrive", "C:") + "\\"
    disk = psutil.disk_usage(system_drive)

    boot_time = psutil.boot_time()
    uptime_seconds = int(datetime.now().timestamp() - boot_time)

    # Health findings
    findings = []
    recommendations = []

    if cpu_usage >= 85:
        findings.append("HIGH CPU UTILIZATION")
        recommendations.append(
            "Investigate processes consuming high CPU resources."
        )

    if memory.percent >= 85:
        findings.append("HIGH MEMORY UTILIZATION")
        recommendations.append(
            "Inspect memory-intensive processes and available RAM."
        )

    if disk.percent >= 90:
        findings.append("LOW DISK CAPACITY")
        recommendations.append(
            "Review disk usage and remove unnecessary files if appropriate."
        )

    if not findings:
        findings.append("NO RESOURCE THRESHOLD EXCEEDED")

    # Overall status
    if any(
        value >= 95
        for value in [cpu_usage, memory.percent, disk.percent]
    ):
        health_status = "CRITICAL"
    elif any(
        value >= 85
        for value in [cpu_usage, memory.percent, disk.percent]
    ):
        health_status = "WARNING"
    else:
        health_status = "HEALTHY"

    return {
        "agent": "Infrastructure Investigation Agent",
        "monitoring_scope": "Local development machine",
        "system": platform.system(),
        "hostname": platform.node(),
        "health_status": health_status,

        "metrics": {
            "cpu_usage_percent": cpu_usage,
            "memory_usage_percent": memory.percent,
            "memory_total_gb": round(memory.total / (1024 ** 3), 2),
            "memory_available_gb": round(
                memory.available / (1024 ** 3), 2
            ),
            "disk_usage_percent": disk.percent,
            "disk_total_gb": round(disk.total / (1024 ** 3), 2),
            "disk_free_gb": round(disk.free / (1024 ** 3), 2),
            "uptime_hours": round(uptime_seconds / 3600, 2)
        },

        "findings": findings,
        "recommendations": recommendations,

        "investigation_time": datetime.now(
            timezone.utc
        ).isoformat()
    }
