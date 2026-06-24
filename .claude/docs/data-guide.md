# Data Guide — Incident Triage System

## Schema Locations

All schemas live in `docs/99_schemas/`. Read these before writing any code.

| Schema file | Purpose | Key fields |
|---|---|---|
| `incident.schema.json` | Raw incident input | `incident_id`, `timestamp`, `source` (enum: logs/alerts/ticket/monitoring), `service`, `environment`, `description`, `signals{}`, `observed_impact{}` |
| `classification.schema.json` | Classification agent output | `incident_id`, `severity` (Sev0–Sev3), `urgency` (Critical/High/Medium/Low), `category`, `confidence`, `reasoning[]`, `signals_used[]` |
| `diagnosis.schema.json` | Diagnosis agent output | `incident_id`, `hypotheses[]` (cause/confidence/evidence/affected_components), `most_likely_cause`, `affected_layer`, `confidence`, `unknowns[]` |
| `recommendation.schema.json` | Recommendation agent output | `incident_id`, `recommended_actions[]` (action/priority/expected_impact), `quick_fix`, `rollback_option`, `runbook_ref`, `confidence` |
| `routing.schema.json` | Routing agent output | `incident_id`, `target_team`, `escalation_level` (L1/L2/L3/SEV_ESCALATION), `routing_confidence`, `routing_fallback` — **note:** `escalation_mode` is NOT a routing agent output; it is orchestrator-computed from `config/priority_matrix.yaml` HITL trigger rules |
| `decision.schema.json` | Final triage decision (composite) | All of the above + `priority` (P1–P4, orchestrator-computed), `triage_outcome`, `hitl_required`, `audit_trail` |
| `synthetic_incident.schema.json` | Synthetic data generator output | Same as incident + `ground_truth_label`, `noise_level`, `seed` |
| `ground_truth.schema.json` | Evaluation ground truth | `incident_id`, `expected_severity`, `expected_urgency`, `expected_root_cause`, `expected_affected_layer`, `expected_routing_team`, `hitl_required` |

---

## Severity Classification Rules

| Severity | Criteria | Example |
|---|---|---|
| Sev0 | Complete service outage, data loss, security breach | "Production database unresponsive, all reads failing" |
| Sev1 | Major functionality degraded, significant user impact | "Payment service latency >10s, 30% error rate" |
| Sev2 | Partial degradation, workaround available | "Batch job delayed, manual retry possible" |
| Sev3 | Minor issue, no user impact | "Non-critical metric threshold crossed" |

---

## Priority Matrix (Orchestrator-Computed)

Priority is computed deterministically by the orchestrator from severity × urgency. Agents never output `priority`.

| Severity \ Urgency | Critical | High | Medium | Low |
|---|---|---|---|---|
| **Sev0** | P1 | P1 | P1 | P1 |
| **Sev1** | P1 | P1 | P2 | P2 |
| **Sev2** | P2 | P2 | P3 | P3 |
| **Sev3** | P3 | P3 | P4 | P4 |

Priority → Escalation Level mapping:
- P1 → SEV_ESCALATION
- P2 → L3
- P3 → L2
- P4 → L1

---

## Escalation Policy (HITL Gate)

HITL is triggered when **any** of these conditions is true:

1. **Priority is P1** (unconditional — every P1 incident requires human review)
2. **Priority is P2 AND classification confidence < 0.5** (low-confidence high-impact)
3. **Category is `security`** (hard gate — regardless of severity, urgency, or confidence)

Non-production incidents (`environment` in {dev, staging, qa, loadtest}) are always `autonomous` — HITL is never triggered.

Escalation modes:
- `blocking` — Sev0: orchestrator pauses and waits for human approval before assembling the final decision
- `non_blocking` — Sev1: preliminary decision returned immediately, human notified in parallel
- `degraded` — low confidence or validation failure: system returns partial result, human notified
- `autonomous` — Sev2/Sev3 or non-production: no human involvement required

---

## Sample Incident Inputs

Use these for testing and evaluation development:

```json
{
  "incident_id": "INC-2026-001",
  "timestamp": "2026-06-22T10:15:00Z",
  "source": "alerts",
  "service": "DatabaseCluster",
  "environment": "prod",
  "description": "Database latency spike observed in production cluster. Query response times exceed 5000ms. Connection pool exhausted.",
  "signals": {
    "logs": ["Connection pool exhausted: 0 of 100 available"],
    "metrics": {"error_rate": null, "latency_p95": 5200, "throughput": null},
    "traces": []
  }
}
```

```json
{
  "incident_id": "INC-2026-002",
  "timestamp": "2026-06-22T11:30:00Z",
  "source": "monitoring",
  "service": "PaymentService",
  "environment": "prod",
  "description": "API latency spike observed in payment service. p99 latency at 8200ms. Upstream timeout errors increasing.",
  "signals": {
    "logs": [],
    "metrics": {"error_rate": 0.23, "latency_p95": 8200, "throughput": null},
    "traces": []
  }
}
```

```json
{
  "incident_id": "INC-2026-003",
  "timestamp": "2026-06-22T14:00:00Z",
  "source": "alerts",
  "service": "ETLPipeline",
  "environment": "prod",
  "description": "Scheduled batch job failed to complete. ETL pipeline stalled at transformation step. No data loss, retry in progress.",
  "signals": {
    "logs": ["BatchJob ETL-TRANSFORM failed: timeout after 3600s"],
    "metrics": {"error_rate": null, "latency_p95": null, "throughput": 0.0},
    "traces": []
  }
}
```

---

## Evaluation Ground Truth Format

Synthetic incident files and ground truth labels are stored in `synthetic_data/` at the project root. The evaluation harness reads from this location. Do not use `eval/golden_inputs/` or `docs/10_data/` — those paths are stale references in older documents.

```
synthetic_data/
    incidents/       ← synthetic incident JSON files (synthetic_incident.schema.json)
    ground_truth/    ← ground truth label files (ground_truth.schema.json)
```

Example ground truth record:

```json
{
  "incident_id": "INC-2026-001",
  "expected_severity": "Sev1",
  "expected_urgency": "High",
  "expected_priority": "P1",
  "expected_root_cause": "Database connection pool exhaustion",
  "expected_affected_layer": "infrastructure",
  "expected_routing_team": "database-ops",
  "expected_triage_outcome": "escalate",
  "hitl_required": true,
  "notes": "Connection pool exhaustion with high latency — clear database infrastructure issue"
}
```

---

## Domain Vocabulary

| Term | Definition |
|---|---|
| Incident | An unplanned disruption or degradation of a service |
| Signal | A data point supporting the incident diagnosis (metric, log entry, alert) |
| Triage | The process of classifying and prioritizing an incident |
| HITL | Human-in-the-Loop — a human approval step in the pipeline |
| Runbook | A documented set of procedures for responding to a specific incident type |
| Golden input | A labelled incident used for evaluation — ground truth is known |
