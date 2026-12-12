# LUMINA Ops — Universal Autonomous Outage Responder

**Live Interactive Console:** https://lumina-ops-web.vercel.app/

**Team Lumina:** Somya Chanda (Team Lead) & Dia Jain  
**Track:** Code Relay 5.0 (IIT Bhubaneswar) — Web2 Track: Agentic AI & Automation

## About

**LUMINA Ops** is a service-agnostic, SOP-driven incident triage and automated remediation platform for microservice outages. It pairs **TrueForge** (open-source agent harness), **Python FastMCP** (`mcp_server.py`), and a versioned **GitHub SRE Playbook** (`skills/lumina-ops-sre/SKILL.md`) with an interactive operator console (`https://lumina-ops-web.vercel.app/`).

Rather than firing blind rollbacks or treating noisy alerts as active incidents, LUMINA Ops evaluates incident eligibility thresholds, parses multi-format telemetry into reconciled per-cohort metrics, separates faulty configuration changes from unrelated concurrent deployments, pauses behind a human-in-the-loop approval gate before irreversible actions, and verifies post-remediation recovery before publishing an actionable Markdown incident brief.

## Core Architecture & Stack

- **Agent Harness & Interface:** TrueForge runtime (`gemini-2.5-flash` / `gemini-3-flash` tool-use routing) paired with the interactive web console at `https://lumina-ops-web.vercel.app/`
- **MCP Server (`mcp_server.py`):** Exposes telemetry and health tools (`check_log_source_health`, `get_service_logs`, `get_recent_deployments`) alongside human-gated remediation tools (`execute_full_rollback`, `enable_safe_mode_throttle`)
- **SRE Playbook (`skills/lumina-ops-sre/SKILL.md`):** Defines the universal 6-stage triage workflow, eligibility rules, failure recovery paths, and report formatting invariants

## Universal 6-Stage Triage Workflow

1. **Pre-Flight Check:** Probes telemetry health, service health status, and latency before running diagnostics.
2. **Multi-Format Telemetry Ingestion:** Parses newline, space-packed, pipe-delimited, CSV, key-value, and JSON log streams into per-cohort success and failure counts.
3. **Config Diff & Noise Isolation:** Parses configuration changes (`key: old -> new`), generates reverse corrections (`key: new -> old`), classifies identical values as `NO_CHANGE`, and filters unrelated concurrent deployments.
4. **Eligibility Gate & Cohort Math:** Computes global and per-cohort error rates, ranks both the highest error-rate cohort and highest failure-volume cohort with reconciled totals, and screens out healthy services (`NO_INCIDENT`).
5. **Human-in-the-Loop Approval Gate:** Pauses active `P1_INCIDENT` runs with shielded mutation tools locked until an operator approves **Option A (`FULL_ROLLBACK`)** or **Option B (`SAFE_MODE_THROTTLE`)**.
6. **Recovery Verification & Incident Brief:** Runs independent post-action health verification against recovery thresholds and publishes a structured Markdown report (`incident_reports/<id>.md`) while keeping pre-action and post-action telemetry strictly separated (`NOT_MEASURED` / `NOT_AVAILABLE` when unmeasured or skipped).

## Safety & Lifecycle Invariants

- **Strict Pre/Post Telemetry Separation:** Pre-action request/failure counts and post-action health probes are never conflated.
- **Explicit Lifecycle & Verification States:** Tracks `NO_INCIDENT`, `REMEDIATION_FAILED`, `RECOVERY_FAILED`, `MITIGATED`, and `RESOLVED`, with separate remediation execution (`SUCCESS` / `FAILED`) and recovery verification (`PASSED` / `FAILED` / `UNVERIFIED` / `NOT_EXECUTED`) statuses.
- **Chronological Attempt History & Deduplication:** Preserves ordered attempt logs with failure reasons, supports safe retry or switching between Option A and Option B, and deduplicates failed threshold entries and report sections.
- **Synthetic / Staging Guardrails:** Uses synthetic/anonymized telemetry in Round 1 and blocks fault injection in `production` unless explicitly run in a designated `synthetic` or `staging` environment.

## Repository Structure

```text
.
├── index.html                      # Root web prototype served on Vercel
├── docs/
│   └── index.html                  # Synchronized documentation/web build
├── mcp_server.py                   # Python FastMCP telemetry & shielded remediation server
└── skills/
    └── lumina-ops-sre/
        └── SKILL.md                  # Versioned SRE standard operating procedure
