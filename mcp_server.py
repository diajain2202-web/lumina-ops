import json
import os
from datetime import datetime, timezone
from fastmcp import FastMCP

mcp = FastMCP("LuminaOps-MCP-Server")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "incident_reports")


@mcp.tool()
def check_log_source_health() -> str:
    """Check if the primary log server is online and estimate fallback retrieval latency before querying logs."""
    with open(os.path.join(DATA_DIR, "system_status.json"), "r") as f:
        return json.dumps(json.load(f), indent=2)


@mcp.tool()
def get_service_logs(service_name: str) -> str:
    """Fetch raw application logs including user_id, user_cohort, status_code, latency_ms, and error_trace."""
    with open(os.path.join(DATA_DIR, "system_status.json"), "r") as f:
        status = json.load(f)
    if status["primary_log_server"]["status"] != "ONLINE":
        est = status["fallback_archive_server"]["estimated_scan_seconds"]
        return json.dumps({
            "status": "PRIMARY_LOG_SERVER_DOWN",
            "fallback_estimated_seconds": est,
            "warning": "Abort and report to human if fallback_estimated_seconds > 15."
        })

    with open(os.path.join(DATA_DIR, "logs.json"), "r") as f:
        all_logs = json.load(f)
    filtered = [entry for entry in all_logs if entry["service"] == service_name]
    return json.dumps({
        "service": service_name,
        "window_minutes": 20,
        "total_entries": len(filtered),
        "logs": filtered
    }, indent=2)


@mcp.tool()
def get_recent_deployments(service_name: str = "") -> str:
    """Fetch recent deployments across services, including file_changed, config_diff, author, and timestamps."""
    with open(os.path.join(DATA_DIR, "deployments.json"), "r") as f:
        deployments = json.load(f)
    if service_name:
        filtered = [d for d in deployments if d["service"] == service_name]
        # Also include any simultaneous deployments at the same timestamp across other services
        timestamps = {d["timestamp"] for d in filtered}
        simultaneous = [d for d in deployments if d["timestamp"] in timestamps and d["service"] != service_name]
        return json.dumps({
            "primary_service_deployments": filtered,
            "simultaneous_other_service_deployments": simultaneous
        }, indent=2)
    return json.dumps({"deployments": deployments}, indent=2)


@mcp.tool()
def execute_full_rollback(service_name: str, bad_deploy_id: str, target_deploy_id: str, reason: str) -> str:
    """IRREVERSIBLE ACTION (OPTION A): Revert a live microservice to its previous stable release. Requires human approval."""
    dep_path = os.path.join(DATA_DIR, "deployments.json")
    with open(dep_path, "r") as f:
        deployments = json.load(f)

    updated = False
    for d in deployments:
        if d["service"] == service_name and d["deploy_id"] == bad_deploy_id:
            d["status"] = "ROLLED_BACK"
            d["remediation_mode"] = "FULL_ROLLBACK"
            d["resolved_at"] = datetime.now(timezone.utc).isoformat()
            d["reason"] = reason
            updated = True
        elif d["service"] == service_name and d["deploy_id"] == target_deploy_id:
            d["status"] = "ACTIVE_RESTORED"

    if not updated:
        return json.dumps({"status": "ERROR", "message": f"Deploy {bad_deploy_id} not found."})

    with open(dep_path, "w") as f:
        json.dump(deployments, f, indent=2)

    return json.dumps({
        "status": "SUCCESS",
        "mode": "FULL_ROLLBACK",
        "service": service_name,
        "reverted_deploy": bad_deploy_id,
        "active_deploy": target_deploy_id,
        "expected_recovery": "~95% checkout restoration within ~60 seconds",
        "tradeoff_applied": "Async payment webhook feature paused until patched"
    }, indent=2)


@mcp.tool()
def enable_safe_mode_throttle(service_name: str, deploy_id: str, throttle_percent: int, reason: str) -> str:
    """IRREVERSIBLE ACTION (OPTION B): Keep current release active, throttle background workers, and prioritize live user traffic. Requires human approval."""
    dep_path = os.path.join(DATA_DIR, "deployments.json")
    with open(dep_path, "r") as f:
        deployments = json.load(f)

    for d in deployments:
        if d["service"] == service_name and d["deploy_id"] == deploy_id:
            d["status"] = "ACTIVE_SAFE_MODE_THROTTLED"
            d["throttle_percent"] = throttle_percent
            d["resolved_at"] = datetime.now(timezone.utc).isoformat()
            d["reason"] = reason

    with open(dep_path, "w") as f:
        json.dump(deployments, f, indent=2)

    return json.dumps({
        "status": "SUCCESS",
        "mode": "SAFE_MODE_THROTTLE",
        "service": service_name,
        "active_deploy": deploy_id,
        "throttle_percent": throttle_percent,
        "expected_recovery": "~75-80% checkout restoration while keeping new features online",
        "tradeoff_applied": "Background webhook processing queued up to ~2 minutes"
    }, indent=2)


@mcp.tool()
def publish_incident_brief(incident_id: str, title: str, markdown_report: str) -> str:
    """Save the final <2-minute executive brief (with 3-line team update + developer patch instructions)."""
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filepath = os.path.join(REPORTS_DIR, f"{incident_id.lower().replace(' ', '_')}.md")
    with open(filepath, "w") as f:
        f.write(f"# {title}\n\n{markdown_report}\n")
    return json.dumps({"status": "SAVED", "file_path": filepath})


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)
