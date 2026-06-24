# Domain Model Overview

## Purpose

This document describes the core domain entities of the Incident Triage System and their relationships.

**Canonical schemas are defined in [`docs/99_schemas/`](../99_schemas/).** This folder contains explanatory prose only — do not add schema files here.

---

## Core Entities

### Incident

The primary input to the system. Represents a raw operational event requiring triage.

Key fields: `incident_id`, `description`, `signals` (logs, metrics, traces), `environment`, `region`, `observed_impact`, `status`

Schema: [`docs/99_schemas/incident.schema.json`](../99_schemas/incident.schema.json)

---

### Classification

The first agent output. Assigns severity, urgency, and confidence to an incident.

Key fields: `severity` (Sev0–Sev3), `urgency` (Critical/High/Medium/Low), `confidence`, `reasoning`

Schema: [`docs/99_schemas/classification.schema.json`](../99_schemas/classification.schema.json)

---

### Diagnosis

The second agent output. Identifies probable root cause and supporting evidence.

Key fields: `hypotheses[]` (cause/confidence/evidence/affected_components), `most_likely_cause`, `affected_layer`, `confidence`, `unknowns[]`

Schema: [`docs/99_schemas/diagnosis.schema.json`](../99_schemas/diagnosis.schema.json)

---

### Recommendation

The third agent output. Produces actionable remediation steps.

Key fields: `recommended_actions[]` (action/priority/expected_impact), `quick_fix`, `rollback_option`, `runbook_ref`, `confidence`

Schema: [`docs/99_schemas/recommendation.schema.json`](../99_schemas/recommendation.schema.json)

---

### Routing

The fourth agent output. Determines which team handles the incident and at what escalation level.

Key fields: `target_team`, `escalation_level`, `escalation_mode`, `routing_confidence`, `routing_fallback`

Schema: [`docs/99_schemas/routing.schema.json`](../99_schemas/routing.schema.json)

---

### Decision

The composite orchestrator output. Aggregates all agent outputs into a final triage record. `priority` (P1–P4) is computed here by the orchestrator from severity × urgency — it is not an agent output.

Key fields: `triage_outcome`, `priority`, `hitl_required`, `audit_trail`

Schema: [`docs/99_schemas/decision.schema.json`](../99_schemas/decision.schema.json)

---

## Entity Relationships

```
Incident
  └── Classification  (severity + urgency → AI-assessed)
        └── Diagnosis (root cause → AI-assessed)
              └── Recommendation (actions → AI-assessed)
                    └── Routing (team + escalation → AI-assessed)
                          └── Decision (priority + hitl → orchestrator-computed)
```

## Computed Fields

`priority` (P1–P4) is derived by the orchestrator — not assessed by any agent:

| | Critical | High | Medium | Low |
|---|---|---|---|---|
| **Sev0** | P1 | P1 | P1 | P1 |
| **Sev1** | P1 | P1 | P2 | P2 |
| **Sev2** | P2 | P2 | P3 | P3 |
| **Sev3** | P3 | P3 | P4 | P4 |
