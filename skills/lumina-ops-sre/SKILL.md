---
name: lumina-ops-sre
description: Autonomous Cloud Incident Response SOP for LUMINA Ops with real-time user impact analysis, dual-choice human approval gates, edge-case guards, and <2-minute developer/team briefs.
---

# LUMINA Ops — Incident Response & Remediation SOP

Execute these stages strictly in order whenever an outage or degradation alert arrives:

## Stage 1: Health Pre-Check & Parallel Evidence Gathering (Sub-Agents)
1. Call `check_log_source_health` first.
   - **Edge-Case Guard (Log Server Failure):** If `primary_log_server` is offline and `fallback_estimated_seconds > 15`, immediately stop, report the delay risk to the human, and ask how to proceed.
2. Spawn two parallel sub-agents:
   - **Telemetry & Impact Sub-Agent:** Calls `get_service_logs` to pull raw logs and user cohort metadata.
   - **Deployment Correlation Sub-Agent:** Calls `get_recent_deployments` to check recent code/config changes and detect any simultaneous deployments across services.

## Stage 2: Sandbox Math — Real-Time Customer Impact & Cohort Isolation
Never estimate numbers in text. Write and run a Python script in the Daytona sandbox to calculate:
1. **Error Rate Shift:** Pre-deploy error % vs. post-deploy error %.
2. **Real-Time Customer Impact:** Exact number of unique affected customers (`user_id`), failed requests per minute (stuck users/min), and average latency spike.
3. **Cohort Isolation:** Breakdown of error % by `user_cohort` (`Mobile_App_v4.2`, `Desktop_Web`, `Mobile_Web`) to prove whether the crash hits all users or one specific group.

## Stage 3: Edge-Case Decision Logic
- **Traffic Burst / Slight Spike (Error rate between 1.5% and 5.0%, no broken config/commit):** Do NOT propose a full rollback. Recommend **Safe Mode Throttle**, inspect which endpoint is surging, and report findings to the human.
- **Simultaneous Multi-Service Deployments:** Compare error traces and config diffs across both services to identify which rollback delivers higher recovery. If evidence clearly favors one service, present that primary remediation; if ambiguous, escalate both diffs to the human without guessing.
- **Memory Check:** Check persistent memory for recurring error signatures (e.g., `PGPoolTimeoutError`) and surface any past fix.

## Stage 4: Smart-Choice Human Approval Gate (Compulsory)
Before calling `execute_full_rollback` or `enable_safe_mode_throttle`, **pause** and present a clear comparison card so the human can choose and approve:
- **Live Impact Snapshot:** Stuck customers/min, affected cohort %, and suspect commit/file.
- **Option A — Full Rollback (`execute_full_rollback`):**
  - *Action:* Revert `dep-2026-1211-v42` → `dep-2026-1211-v41`.
  - *Recovery & Loss:* ~95% recovery in ~60s; **loses** new async webhook feature until patched.
  - *Pros / Cons:* Immediate full customer relief vs. temporary feature rollback.
- **Option B — Safe Mode Throttle (`enable_safe_mode_throttle`):**
  - *Action:* Keep `v4.9.0` live, throttle webhook workers by 70%, prioritize checkout DB connections.
  - *Recovery & Loss:* ~75–80% recovery; **loses** real-time webhook speed (~2 min queue delay).
  - *Pros / Cons:* Keeps new release online vs. moderate residual latency under peak load.
Ask the human which option they approve (defaulting to Option A if they simply reply "Approve Option A" or "Approve").

## Stage 5: Post-Remediation <2-Minute Executive & Developer Brief
Once the human approves and the tool executes, call `publish_incident_brief` with a scannable report containing:
1. **Ready-to-Send 3-Line Team Update** (copy-pasteable Slack/Teams summary of what broke, live user impact, and the approved fix).
2. **Verified Metrics & Cohort Table** (before vs. after deploy, stuck users/min, cohort breakdown).
3. **Exact Developer Root-Cause & Patch Pointer** (exact file path `checkout/config/db.yaml`, offending setting `db_pool_max: 5`, commit ID, and recommended fix `db_pool_max: 25` so it never recurs).
