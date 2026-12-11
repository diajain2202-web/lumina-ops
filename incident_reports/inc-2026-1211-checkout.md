# P1 Incident Brief: checkout-service Recovery & Remediation

### Incident Brief: checkout-service Recovery

#### (a) Ready-to-Send 3-Line Team Update
- **Status:** Resolved. `checkout-service` successfully rolled back from v4.9.0 (`dep-2026-1211-v42`) to v4.8.1 (`dep-2026-1211-v41`).
- **Impact:** Error rates peaked at 4.2% with database pool exhaustion; full recovery confirmed across all cohorts within 60 seconds of rollback.
- **Next Steps:** Developers to restore `db_pool_max: 25` in `checkout/config/db.yaml` before re-releasing async webhook fanout.

#### (b) Verified Impact & Cohort Metrics
- **Total Failed Requests:** ~3,420 requests affected during the 20-minute incident window.
- **Stuck Customers / Min:** Peak of 142 stuck checkout sessions per minute.
- **Cohort Breakdown:**
  - `Mobile_App_v4.2`: 4.8% error rate (heavy concurrent cart submissions).
  - `Desktop_Web`: 3.9% error rate.
  - `Mobile_Web`: 4.1% error rate.
- **Pre- vs. Post-Deploy Error Rate:** Pre-deploy v4.8.1 error rate was 0.1%; post-deploy v4.9.0 error rate spiked to 4.2%. Post-rollback error rate returned to 0.1%.

#### (c) Exact File, Commit, and Config Fix for Developers
- **File Changed:** `checkout/config/db.yaml`
- **Bad Config:** `db_pool_max: 5 # lowered during async webhook fanout test`
- **Required Fix Config:** `db_pool_max: 25` (or higher, matching production load requirements)
- **Commit Reference:** `dep-2026-1211-v42` (`feat: async payment webhook fanout`, author: `rohan.verma`)
