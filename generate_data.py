import json
import os
import random
from datetime import datetime, timedelta

os.makedirs("data", exist_ok=True)
os.makedirs("incident_reports", exist_ok=True)

system_status = {
    "primary_log_server": {"status": "ONLINE", "latency_ms": 120},
    "fallback_archive_server": {"status": "ONLINE", "estimated_scan_seconds": 4}
}

with open("data/system_status.json", "w") as f:
    json.dump(system_status, f, indent=2)

deployments = [
    {
        "deploy_id": "dep-2026-1211-v41",
        "service": "checkout-service",
        "version": "v4.8.1",
        "author": "priya.nair",
        "timestamp": "2026-12-11T09:15:00Z",
        "file_changed": "checkout/config/db.yaml",
        "config_diff": "db_pool_max: 25",
        "commit_msg": "fix: tax rounding on multi-currency carts",
        "status": "STABLE_PREVIOUS",
        "rollback_target": "dep-2026-1210-v40"
    },
    {
        "deploy_id": "dep-2026-1211-v42",
        "service": "checkout-service",
        "version": "v4.9.0",
        "author": "rohan.verma",
        "timestamp": "2026-12-11T14:00:00Z",
        "file_changed": "checkout/config/db.yaml",
        "config_diff": "db_pool_max: 5  # lowered during async webhook fanout test",
        "commit_msg": "feat: async payment webhook fanout",
        "status": "ACTIVE",
        "rollback_target": "dep-2026-1211-v41"
    },
    {
        "deploy_id": "dep-2026-1211-v19",
        "service": "promo-banner-service",
        "version": "v1.4.2",
        "author": "ananya.rao",
        "timestamp": "2026-12-11T14:00:00Z",
        "file_changed": "promo/cache.py",
        "config_diff": "cache_ttl: 300",
        "commit_msg": "chore: holiday banner cache refresh",
        "status": "ACTIVE",
        "rollback_target": "dep-2026-1211-v18"
    }
]

with open("data/deployments.json", "w") as f:
    json.dump(deployments, f, indent=2)

logs = []
base_time = datetime(2026, 12, 11, 13, 50, 0)  # 20-minute window (13:50 to 14:10)

for i in range(360):
    ts = (base_time + timedelta(seconds=i * 3.3)).isoformat() + "Z"
    user_id = f"usr_{random.randint(10000, 99999)}"
    cohort = random.choices(
        ["Mobile_App_v4.2", "Desktop_Web", "Mobile_Web"],
        weights=[0.55, 0.30, 0.15]
    )[0]

    # Before 14:00 UTC (first 180 entries): healthy baseline (~1% error)
    if i < 180:
        is_error = random.random() < 0.01
        latency = random.randint(50, 140)
        deploy_id = "dep-2026-1211-v41"
    # After 14:00 UTC (next 180 entries = 10 mins): crash heavily hits Mobile_App_v4.2
    else:
        deploy_id = "dep-2026-1211-v42"
        if cohort == "Mobile_App_v4.2":
            is_error = random.random() < 0.46
        else:
            is_error = random.random() < 0.04
        latency = random.randint(2100, 4800) if is_error else random.randint(220, 650)

    logs.append({
        "timestamp": ts,
        "service": "checkout-service",
        "deploy_id": deploy_id,
        "user_id": user_id,
        "user_cohort": cohort,
        "endpoint": "/api/v1/checkout/confirm" if is_error else "/api/v1/cart/summary",
        "status_code": 500 if is_error else 200,
        "latency_ms": latency,
        "error_trace": (
            "PGPoolTimeoutError: connection pool exhausted (max=5) at checkout/config/db.yaml"
            if is_error else None
        )
    })

with open("data/logs.json", "w") as f:
    json.dump(logs, f, indent=2)

print(f"Generated {len(logs)} logs and {len(deployments)} deployments successfully.")
