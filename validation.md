# Validation Plan — Incident Triage System

**Status:** PENDING STAGING DEPLOYMENT
**Author:** Lina (Operations Engineer)
**Spec:** incident-triage-system
**Gate:** Deployment Gate — requires live Azure staging environment
**Traces:** NFR-001, NFR-002, NFR-009, TC-220, TC-221, TC-222, TC-224, TC-230, TC-231, TC-232-XSS, TC-194-D, AC-027
**Excluded:** TC-223 — infeasible in staging/live-LLM, cannot control Azure OpenAI invalid responses (test-plan Run 2 critique 2026-06-24)

---

## Prerequisites

Before executing any test suite, confirm all of the following:

- [ ] Bicep templates deployed to staging resource group (`its-staging-rg`) via:
  ```bash
  az deployment group create \
    --resource-group its-staging-rg \
    --template-file infrastructure/main.bicep \
    --parameters infrastructure/parameters.bicepparam
  ```
- [ ] Azure OpenAI live endpoint configured and responding (GPT-4o deployment active)
- [ ] Two Azure AD test users provisioned:
  - **User A**: assigned `IncidentResponder` App Role
  - **User B**: authenticated but without `IncidentResponder` role
- [ ] Event Hub consumer connected to `notification-events` hub for delivery verification
- [ ] React SPA deployed to Web App and accessible at staging URL
- [ ] Application Insights live — traces visible in portal within 5 minutes of test execution
- [ ] `host.json` deployed with `maxOutstandingRequests: 200`, `maxConcurrentOrchestratorFunctions: 10`

---

## Test Suites

---

### Suite 1: Performance Tests

**Requirements:** NFR-001 (p95 E2E < 2000ms), NFR-002 (per-agent latency targets)
**Tool:** `locust` or `k6` against APIM gateway URL

#### TC-220: End-to-End Latency Under Load

**Trace:** NFR-001, TC-220
**Method:** Submit 100 incident payloads (mix of SEV-0, SEV-1, SEV-2, SEV-3) via APIM gateway using live Azure OpenAI. Measure wall-clock time from POST `/incidents` response to `status: triage_complete` in Table Storage.

**Acceptance Criterion:**
- p95 E2E latency < 2000ms across all 100 incidents
- Zero unhandled 5xx responses

**Procedure:**
1. Prepare 100 incident payloads using `synthetic_data/` dataset
2. Submit concurrently (max 5 concurrent) via APIM gateway with User A bearer token
3. Poll Table Storage `incidents` table for `status = triage_complete`
4. Measure latency per incident; compute p95
5. Verify Application Insights shows per-stage traces

**Pass Criteria:** p95 ≤ 2000ms; 0 unhandled exceptions in App Insights

---

#### TC-221: Per-Agent Latency Targets

**Trace:** NFR-002, TC-221
**Method:** Query Application Insights custom metrics for per-agent duration after TC-220 load run.

**Agent latency targets (p95):**
| Agent | Target |
|-------|--------|
| ClassificationAgent | < 800ms |
| DiagnosisAgent | < 1000ms |
| RecommendationAgent | < 600ms |
| RoutingAgent | < 200ms |

**Procedure:**
1. After TC-220 completes, query App Insights: `customMetrics | where name == "agent_duration_ms"` grouped by `agent_type`
2. Compute p95 per agent
3. Compare against targets above

**Pass Criteria:** All four agents within p95 targets

---

#### TC-222: Routing Agent Deterministic Latency

**Trace:** NFR-002, TC-222
**Method:** Submit 50 incidents where routing is deterministic (SEV-0 → P1 on-call, SEV-3 → self-service). Measure RoutingAgent duration in App Insights.

**Acceptance Criterion:** RoutingAgent p95 < 200ms (deterministic path, no LLM call)

**Procedure:**
1. Submit 50 SEV-0 and SEV-3 incidents (25 each) where routing is rule-based
2. Extract `agent_duration_ms` for RoutingAgent from App Insights
3. Compute p95

**Pass Criteria:** p95 ≤ 200ms for routing-only path

---

#### TC-224: HITL Polling Concurrency

**Trace:** NFR-002, TC-224
**Method:** Simulate 10 concurrent HITL dashboard polling sessions against the HITL status endpoint.

**Acceptance Criterion:** p95 polling response time < 1000ms under 10 concurrent sessions

**Procedure:**
1. Trigger 10 incidents that enter HITL pending state (SEV-0 or SEV-1)
2. Open 10 concurrent polling sessions (GET `/incidents/{id}/actions`, 2-second poll interval)
3. Authenticate each session as User A
4. Measure response time per poll request; compute p95

**Pass Criteria:** p95 ≤ 1000ms; no 429 rate-limit responses

---

### Suite 2: Security Tests

**Requirements:** NFR-009, TC-230, TC-231, TC-232-S, TC-232-XSS

#### TC-230: Blob Immutability Policy Active

**Trace:** NFR-008, TC-230
**Method:** Attempt to overwrite a committed blob in the `incident-archives` container.

**Acceptance Criterion:** PUT to a committed blob returns HTTP 409 Conflict

**Procedure:**
1. Submit an incident and confirm its archive blob exists in `incident-archives`
2. Attempt `az storage blob upload --overwrite true` to the same blob path
3. Expect HTTP 409 (ImmutabilityPolicyViolation)

**Pass Criteria:** PUT returns 409; blob content unchanged; no data loss

---

#### TC-231: Unauthenticated HITL Endpoint Returns 401

**Trace:** NFR-009, TC-231
**Method:** POST to HITL action endpoint without Authorization header.

**Acceptance Criterion:** HTTP 401 Unauthorized

**Procedure:**
1. POST `/incidents/{id}/actions` with no Authorization header via APIM gateway
2. Verify response is 401

**Pass Criteria:** HTTP 401; response body does not reveal internal details

---

#### TC-232-S: Authenticated Without Role Returns 403

**Trace:** NFR-009, TC-232-S
**Method:** POST to HITL action endpoint authenticated as User B (no `IncidentResponder` role).

**Acceptance Criterion:** HTTP 403 Forbidden

**Procedure:**
1. Obtain bearer token for User B (authenticated, no `IncidentResponder` role)
2. POST `/incidents/{id}/actions` with User B token
3. Verify response is 403

**Pass Criteria:** HTTP 403; action not applied to incident

---

#### TC-232-XSS: XSS in Incident Description Rendered as Escaped Text

**Trace:** NFR-009, TC-232-XSS
**Method:** Submit an incident with an XSS payload in the description field. Verify the staging dashboard renders it as escaped text.

**XSS Payload:**
```
<script>alert('xss')</script>
```

**Procedure:**
1. Submit incident with description: `<script>alert('xss')</script> — Database outage on prod-db-01`
2. Authenticate as User A; navigate to the incident detail page on the staging dashboard
3. Verify no JavaScript alert fires
4. Inspect DOM: `<script>` must appear as escaped HTML entities (`&lt;script&gt;`)

**Tool:** Playwright `page.evaluate` to assert no alert dialogs fired

**Pass Criteria:** Zero alert dialogs; description rendered as `&lt;script&gt;alert('xss')&lt;/script&gt;`

---

### Suite 3: Notification Tests

**Requirement:** AC-027 — all 5 event types confirmed delivered to Event Hub

#### All 5 Event Types: Event Hub Delivery Confirmation

**Trace:** AC-027, FR-047
**Method:** Trigger all 5 notification event types; confirm delivery to `notification-events` Event Hub.

**Event Types:**
| # | Event Type | Trigger |
|---|-----------|---------|
| 1 | `incident_ingested` | POST new incident to ingestion endpoint |
| 2 | `triage_complete` | Incident completes full pipeline without HITL |
| 3 | `hitl_requested` | SEV-0 or SEV-1 incident enters HITL pending state |
| 4 | `hitl_timeout` | HITL pending incident exceeds timeout window |
| 5 | `hitl_resolved` | HITL action submitted by User A |

**Procedure:**
1. Connect an Event Hub consumer to `notification-events` hub (consumer group: `$Default`)
2. Trigger each event type sequentially
3. Confirm each event arrives in the consumer within 30 seconds
4. Validate event schema against `docs/99_schemas/` notification schema

**Pass Criteria:** All 5 event types confirmed delivered; schema validation passes

---

### Suite 4: Accessibility Tests

**Requirement:** NFR-015, TC-194-D, AC-022

#### TC-194-D: axe-core Zero Violations on Staging Dashboard

**Trace:** NFR-015, TC-194-D, AC-022
**Method:** Run axe-core accessibility scan against the live staging dashboard.

**Pages to scan:**
- Dashboard home (incident list)
- Incident detail page (with HITL action panel)
- HITL action dialog (P1 focus-trap modal)

**Procedure:**
1. Navigate to staging dashboard as User A (authenticated)
2. Run `axe-core` (via Playwright + `@axe-core/playwright`) on each page
3. Collect violations by severity: critical, serious, moderate, minor
4. Assert zero critical and zero serious violations

**Tool:**
```bash
npx playwright test frontend/tests/accessibility.spec.ts --project=chromium
```

**Pass Criteria:** Zero critical violations; zero serious violations; moderate/minor documented

---

## Sign-off

Upon passing all test suites above in the staging environment:

| Suite | Tester | Result | Date |
|-------|--------|--------|------|
| Suite 1: Performance | Lina / Maia | PENDING | — |
| Suite 2: Security | Lina / Maia | PENDING | — |
| Suite 3: Notifications | Lina | PENDING | — |
| Suite 4: Accessibility | Maia | PENDING | — |

**Maia (Quality Manager) signs validation.md upon passing all test suites in staging.**

Signed: _____________________________ Date: _____________

---

## Exclusions and Known Gaps

| Item | Rationale |
|------|-----------|
| TC-223 | Infeasible in staging/live-LLM — cannot control Azure OpenAI invalid responses. Excluded per test-plan Run 2 critique (2026-06-24). Covered by unit tests with MockLLMClient instead. |
| `orchestration_instance_id` write-back | Requires Azure Functions Durable Functions adapter wiring. Placeholder exists in `src/orchestrator/ingest.py`. Deployment prerequisite for full E2E flow. |

---

## Next Steps After Sign-off

1. `maia` signs this document
2. Run `/approve validation` in Claude Code to advance spec to complete
3. Run `/learning-loop` to capture retrospective and improvement opportunities
4. Promote staging Bicep parameters to production with `environment = 'production'`
5. Execute production deployment via:
   ```bash
   az deployment group create \
     --resource-group its-prod-rg \
     --template-file infrastructure/main.bicep \
     --parameters infrastructure/parameters.prod.bicepparam
   ```
