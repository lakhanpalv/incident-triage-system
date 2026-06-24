# Incident Triage System — Evaluation Framework (Entry-Point Summary)

> **Authority notice:** This is a high-level entry-point summary. Canonical evaluation documentation is in:
> - [`docs/08_evaluation/metrics.md`](08_evaluation/metrics.md) — evaluation metrics
> - [`docs/08_evaluation/scoring_methodology.md`](08_evaluation/scoring_methodology.md) — scoring rules per agent
> - [`docs/08_evaluation/evaluation_pipeline_ci_spec.md`](08_evaluation/evaluation_pipeline_ci_spec.md) — CI/CD pipeline spec
>
> If this file and the numbered docs conflict, the numbered docs are authoritative.

---

# Incident Triage System — Evaluation Framework

## 1. Purpose of the Evaluation Framework

The evaluation framework ensures that the **Incident Triage System behaves consistently, safely, and predictably** as the system evolves.

Unlike traditional software systems, AI-assisted systems introduce non-deterministic behavior due to:

- LLM inference variability
- prompt updates
- model upgrades
- environmental changes

The evaluation framework is designed to detect:

- prompt drift
- model output instability
- schema violations
- policy failures
- unexpected behavioral changes

This allows the project to follow an **evaluation-driven development approach**.

---

# 2. Evaluation Philosophy

The system follows several evaluation principles.

## Deterministic Evaluation

Even though LLMs are probabilistic, the system aims for **stable and repeatable outputs** under evaluation conditions.

This is achieved by controlling:

- temperature
- prompt version
- input dataset

## Schema Enforcement

All evaluation outputs must pass **schema validation** before assertions are evaluated.

## Behavioral Assertions

Evaluation focuses on **behavioral correctness**, not exact text matching.

Example:

Correct behavior:
- severity classification
- escalation decision
- triage outcome category

Not required:
- identical wording of summaries

## Regression Detection

Every code or prompt change should be validated against a **stable dataset of incident scenarios**.

---

# 3. Evaluation Directory Structure

The evaluation system is organized inside the `eval/` directory.

```
eval/
│
├── golden_inputs/
│
├── assertions/
│
├── adversarial/
│
├── integration/
│
└── run_regression.py
```

Each folder serves a specific purpose in the evaluation process.

---

# 4. Golden Inputs

Golden inputs represent **representative incident scenarios** used for regression testing.

These inputs simulate real-world operational situations that the triage system must handle correctly.

Example incident scenarios include:

- database latency spikes
- API outage alerts
- memory exhaustion
- partial service degradation
- suspicious monitoring signals

Golden inputs are stored as structured files.

Example format:

```
{
  "incident_id": "INC001",
  "input_text": "Database latency spike observed across production cluster",
  "expected_behavior": {
    "severity": "Sev1",
    "urgency": "High"
  }
}
```

The purpose of golden inputs is to ensure that **core triage behavior remains stable across changes**.

---

# 5. Assertion Framework

Assertions validate the behavior of the system against expectations.

Assertions typically verify:

- severity classification
- urgency classification
- triage outcome category
- presence of signals
- schema compliance

Example assertion:

```
severity in ["Sev0", "Sev1", "Sev2", "Sev3", "Sev4"]
```

Another example:

```
if severity == "Sev0":
    hitl_mode == "blocking"
```

Assertions focus on **system decisions rather than textual similarity**.

---

# 6. Adversarial Tests

Adversarial tests evaluate how the system handles **ambiguous, incomplete, or misleading inputs**.

These tests ensure the system behaves safely when confronted with:

- vague incident descriptions
- contradictory signals
- insufficient information
- noisy alerts

Example adversarial input:

```
"System seems weird today, maybe some alerts but not sure."
```

Expected behavior:

- low confidence classification
- request clarification
- avoid incorrect high-severity classification

Adversarial testing improves system **robustness and safety**.

---

# 7. Integration Tests

Integration tests validate the **full runtime pipeline**.

These tests ensure that:

- the API layer works correctly
- the runtime orchestrator executes all steps
- the LLM client is invoked properly
- schema validation executes correctly
- policy evaluation triggers when required

Integration tests simulate the full flow:

```
HTTP Request
    ↓
Runtime Orchestrator
    ↓
LLM Inference
    ↓
Schema Validation
    ↓
Policy Evaluation
    ↓
Structured Response
```

Integration tests verify that the system works **as a cohesive service**, not just isolated modules.

---

# 8. Regression Runner

The evaluation harness is executed through:

```
run_regression.py
```

Responsibilities of the regression runner:

1. Load golden input scenarios
2. Invoke runtime orchestrator
3. Capture system output
4. validate schema compliance
5. run behavioral assertions
6. report failures

Example evaluation flow:

```
Load golden inputs
      ↓
Run incident triage
      ↓
Validate schema
      ↓
Apply assertions
      ↓
Record pass/fail results
```

Regression output typically includes:

- passed tests
- failed tests
- schema validation errors
- policy violations

---

# 9. Evaluation Modes

The system supports multiple evaluation modes.

## Production Mode

Normal runtime behavior.

Characteristics:

- real incident processing
- telemetry capture
- normal model temperature

## Evaluation Mode

Deterministic behavior for testing.

Characteristics:

- controlled temperature
- consistent prompts
- regression tracking

Example configuration:

```
RUN_MODE=eval
LLM_TEMPERATURE=0
```

Evaluation mode helps produce **stable outputs for testing**.

---

# 10. Evaluation Metrics

The evaluation framework may track several metrics.

### Schema Compliance Rate

Percentage of runs producing valid structured outputs.

### Severity Classification Accuracy

Percentage of incidents correctly classified.

### Escalation Policy Accuracy

Whether HITL rules triggered correctly.

### Output Stability

Consistency of model outputs across repeated runs.

These metrics help measure **system reliability over time**.

---

# 11. Continuous Evaluation Strategy

Evaluation should be executed whenever:

- prompts are modified
- models are upgraded
- schema changes occur
- runtime logic is updated

Recommended workflow:

```
Code Change
    ↓
Run Regression Suite
    ↓
Review Failures
    ↓
Approve or Fix
```

This workflow ensures that system improvements do not introduce regressions.

---

# 12. Future Evaluation Enhancements

Several improvements may be added to the evaluation framework.

### Semantic Similarity Evaluation

Use embedding similarity to compare summaries with expected outputs.

### Drift Detection

Track changes in model behavior across time.

### Automated Scoring

Introduce quantitative scoring for triage quality.

### CI/CD Integration

Run regression tests automatically during deployment pipelines.

---

# 13. Why Evaluation Matters

AI systems can degrade silently when:

- prompts change
- models are upgraded
- infrastructure evolves

Without evaluation, such changes may go unnoticed.

The evaluation framework ensures that the **Incident Triage System remains reliable, safe, and predictable**, even as the project evolves.