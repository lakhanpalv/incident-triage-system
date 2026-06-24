# Evaluation Pipeline CI Spec

## Purpose

Defines how the incident triage system is evaluated in a repeatable, automated manner using synthetic and golden datasets.

This pipeline ensures:

* correctness of agent outputs
* regression detection
* adherence to schema contracts
* production readiness

---

# 1. Evaluation Pipeline Overview

## End-to-End Flow

```
Load Dataset (synthetic + golden)
        ↓
Normalize Input (incident.schema.json)
        ↓
Execute Full Pipeline (state machine)
        ↓
Capture Agent Outputs
        ↓
Validate Against Schemas
        ↓
Compare Against Ground Truth
        ↓
Compute Scores
        ↓
Generate Report
        ↓
CI Pass / Fail Decision
```

---

# 2. Inputs

## 2.1 Synthetic Dataset

Location:

```
synthetic_data/incidents/       ← synthetic incident files
synthetic_data/ground_truth/    ← ground truth label files
```

Contents:

* synthetic incidents (`synthetic_incident.schema.json`)
* ground truth labels (`ground_truth.schema.json`)

---

## 2.2 Golden Dataset

Location:

```
docs/10_data/golden_incident_trace.md
```

Purpose:

* deterministic evaluation
* baseline validation

---

## 2.3 Schemas

Location:

```
docs/99_schemas/
```

Used for:

* input validation
* output validation

---

# 3. Execution Engine

The pipeline must execute the **full orchestrated flow**:

```
CLASSIFY → DIAGNOSE → RECOMMEND → ROUTE
```

Constraints:

* no shortcuts or isolated agent testing
* must reflect production execution
* all state transitions logged

---

# 4. Validation Layer

Each agent output must:

* conform to its schema
* pass strict JSON validation
* reject malformed responses

## Failure Handling

| Failure Type        | Action              |
| ------------------- | ------------------- |
| schema violation    | mark test as failed |
| missing field       | fail                |
| type mismatch       | fail                |
| null critical field | fail                |

---

# 5. Evaluation Logic

Each incident produces:

```
evaluation_result = {
  classification_score,
  diagnosis_score,
  recommendation_score,
  routing_score,
  overall_score
}
```

---

## 5.1 Comparison Method

| Component  | Compared Against         |
| ---------- | ------------------------ |
| severity   | ground truth severity    |
| root cause | ground truth root_cause  |
| actions    | resolution_class         |
| routing    | expected team/escalation |

---

# 6. Scoring Aggregation

For a dataset of N incidents:

```
overall_accuracy = sum(correct_predictions) / N
```

Also compute:

* per-agent accuracy
* per-category breakdown
* confidence calibration

---

# 7. CI/CD Integration

## Trigger Points

* pull request
* merge to main
* scheduled nightly runs

---

## Pipeline Steps

```
1. Checkout repo
2. Load datasets
3. Run evaluation pipeline
4. Generate metrics
5. Compare with baseline
6. Determine pass/fail
```

---

## Pass/Fail Criteria

Example thresholds:

* severity accuracy ≥ 85%
* root cause accuracy ≥ 70%
* schema compliance = 100%
* no critical failures

Failure of any condition → CI fails

---

# 8. Output Artifacts

Generated per run:

```
eval/reports/
    ├── run_<timestamp>.json
    ├── summary_report.md
    └── regression_diff.json
```

---

# 9. Regression Detection

Compare current run with baseline:

```
delta = current_score - baseline_score
```

Rules:

* negative delta beyond threshold → fail
* stable or improved → pass

---

# 10. Observability Hooks

Log:

* per-agent latency
* token usage
* failure counts
* retry frequency

---

# 11. Key Constraints

* evaluation must be deterministic
* datasets must be version-controlled
* results must be reproducible

---

# 12. Non-Goals

* real-time evaluation
* human feedback loops (handled separately)
* training optimization

---

# Final Principle

> If a change cannot pass evaluation, it cannot be deployed.
