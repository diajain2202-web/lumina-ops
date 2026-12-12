# LUMINA Ops — Autonomous Cloud & Backend Outage Responder

**Team Lumina** (Somya Chanda & Dia Jain) · FET, JAIN (Deemed-to-be University), Bengaluru
**Competition:** IIT Bhubaneswar Code Relay 5.0 · **Track:** Web2 — Agentic AI & Automation (TrueFoundry)

- **Live Interactive Prototype:** https://diajain2202-web.github.io/lumina-ops/
- **End-to-End Demo Video:** https://drive.google.com/drive/folders/1VYoL1Fz7NINv5Yln0uI0bFFzX4B-eW7i?usp=sharing
- **SRE Playbook (`SKILL.md`):** [`skills/lumina-ops-sre/SKILL.md`](skills/lumina-ops-sre/SKILL.md)
- **Generated Incident Brief:** [`incident_reports/inc-2026-1211-checkout.md`](incident_reports/inc-2026-1211-checkout.md)

## Overview
**LUMINA Ops** is an SOP-driven autonomous outage responder built on **TrueForge** and **Model Context Protocol (MCP)**. When a P1 alert fires, it validates log-source health, isolates true culprit deployments from concurrent healthy releases, quantifies customer cohort impact, pauses behind human-in-the-loop approval gates before mutating production, and publishes a dual-action Markdown incident brief.

## Architecture
1. **TrueForge Runtime (`Gemini 3.5 Flash`):** Orchestrates 6-stage triage, interactive Option A / Option B approval cards, and protocol-level tool shielding.
2. **Python FastMCP Server (`mcp_server.py` on port `8000`):** Exposes read-only telemetry tools (`check_log_source_health`, `get_service_logs`, `get_recent_deployments`), shielded mutation tools (`execute_full_rollback`, `enable_safe_mode_throttle`), and `publish_incident_brief`.
3. **Versioned GitHub Skill (`skills/lumina-ops-sre/SKILL.md`):** Enforces pre-flight latency checks, cross-service deploy filtering, cohort impact math, and standardized report schemas.

## Run Locally
```bash
pip install fastmcp
python3 mcp_server.py
```
Connect TrueForge to `http://127.0.0.1:8000/mcp`, attach `skills/lumina-ops-sre/SKILL.md`, and trigger a P1 alert for `checkout-service`.
