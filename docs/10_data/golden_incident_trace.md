# Golden Incident Trace — End-to-End System Execution

This is the **reference execution artifact** for INC-1042. It defines the expected output of every
agent in the pipeline for this incident and serves as the baseline for regression testing.

Any change to agent prompts, schemas, or orchestration logic that causes deviation from these
expected outputs must be reviewed and this trace updated deliberately.

---

## Incident Input

```json
{
  "incident_id": "INC-1042",
  "timestamp": "2026-06-22T10:12:00Z",
  "source": "monitoring",
  "service": "PaymentService",
  "environment": "prod",
  "region": "ca-central-1",
  "description": "Checkout failures spiked to 18% in Canada region",
  "signals": {
    "logs": [
      "DB timeout error on payment_authorization",
      "connection pool exhausted"
    ],
    "metrics": {
      "error_rate": 0.18,
      "latency_p95": 3200,
      "throughput": null
    },
    "traces": []
  },
  "observed_impact": {
    "users_affected": "unknown",
    "latency_change": 3200,
    "error_rate_change": 0.18
  },
  "status": "open"
}
```

---

## State: CLASSIFY

**Agent:** Classification Agent
**Expected output** (conforms to `docs/99_schemas/classification.schema.json`):

```json
{
  "incident_id": "INC-1042",
  "severity": "Sev1",
  "urgency": "High",
  "category": "infra",
  "confidence": 0.87,
  "reasoning": [
    "18% checkout failure rate on PaymentService indicates major functionality degradation affecting a revenue-critical path — Sev1",
    "DB timeout on payment_authorization with connection pool exhaustion is a concrete infrastructure failure, not a transient spike",
    "Latency p95 of 3200ms (baseline typically <500ms) confirms significant degradation",
    "Urgency is High: failure is active and stable at 18%, not spreading further but causing sustained revenue impact",
    "Environment is prod, region ca-central-1 — no non-production cap applies"
  ],
  "signals_used": [
    "logs: DB timeout error on payment_authorization",
    "logs: connection pool exhausted",
    "metrics: error_rate=0.18",
    "metrics: latency_p95=3200"
  ]
}
```

**Scoring baseline:**
- `severity`: Sev1 (exact match = 1.0)
- `urgency`: High (exact match = 1.0)
- `category`: infra (exact match = 1.0)

---

## Orchestrator: Priority Derivation

**Input:** severity=Sev1, urgency=High
**Matrix lookup:** Sev1 × High → **P1**
**HITL required:** true (P1 always triggers HITL)
**Escalation level:** SEV_ESCALATION (P1 → SEV_ESCALATION)
**Escalation mode:** non_blocking (Sev1 → non_blocking per FR-042)

---

## State: DIAGNOSE

**Agent:** Diagnosis Agent
**Input:** incident + classification output above
**Expected output** (conforms to `docs/99_schemas/diagnosis.schema.json`):

```json
{
  "incident_id": "INC-1042",
  "hypotheses": [
    {
      "cause": "Database connection pool exhaustion on payment_authorization service causing cascading DB timeouts",
      "confidence": 0.90,
      "evidence": [
        "logs: connection pool exhausted",
        "logs: DB timeout error on payment_authorization",
        "metrics: latency_p95=3200ms (consistent with pool wait time, not query execution time)",
        "metrics: error_rate=0.18 (sustained, not spiking — consistent with pool saturation)"
      ],
      "affected_components": ["PaymentService", "payment_authorization DB", "ca-central-1 connection pool"]
    },
    {
      "cause": "Upstream traffic spike exceeding connection pool capacity",
      "confidence": 0.35,
      "evidence": [
        "metrics: error_rate=0.18 (could indicate sudden load increase)",
        "logs: connection pool exhausted"
      ],
      "affected_components": ["PaymentService", "ca-central-1 load balancer"]
    }
  ],
  "most_likely_cause": "Database connection pool exhaustion on payment_authorization service causing cascading DB timeouts",
  "affected_layer": "infrastructure",
  "confidence": 0.90,
  "unknowns": [
    "Connection pool size configuration — needed to determine if pool is undersized or leaking",
    "DB query execution times — would distinguish pool wait exhaustion from slow query regression",
    "Recent deployment or configuration change to PaymentService or DB — would confirm or rule out regression hypothesis",
    "Traffic volume in ca-central-1 at time of incident — would confirm or rule out traffic spike hypothesis"
  ]
}
```

**Scoring baseline:**
- `most_likely_cause`: connection pool exhaustion (exact/semantic match = 1.0)
- `affected_layer`: infrastructure (exact match = 1.0)

---

## State: RECOMMEND

**Agent:** Recommendation Agent
**Input:** classification + diagnosis output above
**Expected output** (conforms to `docs/99_schemas/recommendation.schema.json`):

```json
{
  "incident_id": "INC-1042",
  "recommended_actions": [
    {
      "action": "Restart the database connection pool on the payment_authorization service to immediately release exhausted connections",
      "priority": "high",
      "expected_impact": "Restores checkout availability within 1-2 minutes by clearing the exhausted pool"
    },
    {
      "action": "Increase the connection pool size limit on payment_authorization DB by 50% as a temporary mitigation",
      "priority": "high",
      "expected_impact": "Reduces likelihood of re-exhaustion while root cause is investigated"
    },
    {
      "action": "Check for connection leaks in PaymentService code — look for unclosed DB connections in the payment_authorization flow",
      "priority": "medium",
      "expected_impact": "Identifies whether pool exhaustion is caused by a code regression or a capacity shortfall"
    },
    {
      "action": "Review recent deployments to PaymentService or payment_authorization DB configuration in the last 24 hours",
      "priority": "medium",
      "expected_impact": "Rules out or confirms a deployment regression as the root cause"
    }
  ],
  "quick_fix": "Restart the connection pool on payment_authorization service",
  "rollback_option": null,
  "runbook_ref": "runbook/database/connection-pool-exhaustion",
  "confidence": 0.85
}
```

**Scoring baseline:**
- `resolution_class`: restart (primary action) + config_fix (pool size)

---

## State: ROUTE

**Agent:** Routing Agent
**Input:** classification + diagnosis + computed priority=P1
**Expected output** (conforms to `docs/99_schemas/routing.schema.json`):

```json
{
  "incident_id": "INC-1042",
  "target_team": "payments-platform",
  "escalation_level": "SEV_ESCALATION",
  "escalation_mode": "non_blocking",
  "routing_confidence": 0.88,
  "routing_fallback": false,
  "reasoning": [
    "Service is PaymentService — maps to payments-platform team ownership",
    "Category is infra with affected component payment_authorization DB — payments-platform owns this DB service",
    "Priority P1 derived from Sev1 × High urgency — maps to SEV_ESCALATION level",
    "Sev1 (not Sev0) — escalation mode is non_blocking per HITL policy",
    "No security indicators — no security-ops override required"
  ]
}
```

**Scoring baseline:**
- `expected_team`: payments-platform (exact match = 1.0)
- `expected_escalation_level`: SEV_ESCALATION (exact match = 1.0)

---

## State: HITL_GATE

**Trigger:** P1 unconditionally requires HITL (FR-032)
**Mode:** non_blocking — system returns preliminary decision immediately, human review in parallel

---

## Final Decision Record

**Expected output** (conforms to `docs/99_schemas/decision.schema.json`):

```json
{
  "incident_id": "INC-1042",
  "timestamp": "2026-06-22T10:12:04Z",
  "severity": "Sev1",
  "urgency": "High",
  "priority": "P1",
  "triage_outcome": "escalate",
  "hitl_required": true,
  "escalation_mode": "non_blocking",
  "confidence": 0.85,
  "reasoning_trace": [
    "Classification: Sev1/High — 18% checkout failure on revenue-critical payment path, connection pool exhaustion confirmed",
    "Diagnosis: DB connection pool exhausted on payment_authorization (confidence 0.90) — resource_exhaustion",
    "Recommendation: Restart connection pool (quick fix), increase pool size, investigate connection leaks",
    "Routing: payments-platform team, SEV_ESCALATION, non_blocking HITL",
    "Priority P1 derived from Sev1 × High urgency matrix — HITL triggered unconditionally"
  ],
  "recommended_action": "Restart the connection pool on payment_authorization service",
  "fallback_actions": [
    "Route to default on-call if payments-platform does not respond within HITL timeout",
    "Increase connection pool size as temporary mitigation"
  ],
  "audit_trail": {
    "classification_id": "clf-INC-1042-001",
    "diagnosis_id": "diag-INC-1042-001",
    "recommendation_id": "rec-INC-1042-001",
    "routing_id": "route-INC-1042-001"
  }
}
```

---

## Overall Scoring Baseline

| Agent | Field | Expected | Score Rule |
|---|---|---|---|
| Classification | severity | Sev1 | exact match = 1.0 |
| Classification | urgency | High | exact match = 1.0 |
| Classification | category | infra | exact match = 1.0 |
| Orchestrator | priority | P1 | deterministic — pass/fail |
| Diagnosis | most_likely_cause | connection pool exhaustion | semantic match = 0.7–1.0 |
| Diagnosis | affected_layer | infrastructure | exact match = 1.0 |
| Recommendation | resolution_class | restart + config_fix | exact match = 1.0 |
| Routing | target_team | payments-platform | exact match = 1.0 |
| Routing | escalation_level | SEV_ESCALATION | exact match = 1.0 |
| Decision | hitl_required | true | exact match = 1.0 |
| Decision | triage_outcome | escalate | exact match = 1.0 |

**Expected overall score:** ≥ 0.90 (this is a clean, high-signal incident — a score below 0.85 indicates a regression)
