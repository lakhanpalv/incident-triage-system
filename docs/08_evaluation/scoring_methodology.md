# Scoring Methodology

## Purpose

Defines how agent outputs are evaluated against ground truth and how scores are computed.

This ensures:

* objective measurement
* consistency across runs
* meaningful performance signals

---

# 1. Scoring Dimensions

Each incident is evaluated across four dimensions:

1. Classification
2. Diagnosis
3. Recommendation
4. Routing

---

# 2. Classification Scoring

## Fields Evaluated

* severity
* category

## Rules

* exact match → 1.0
* partial match → 0.5 (optional)
* incorrect → 0.0

## Output

```
classification_score ∈ [0, 1]
```

---

# 3. Diagnosis Scoring

## Fields Evaluated

* most_likely_cause
* hypothesis alignment

## Rules

* exact root cause match → 1.0
* semantically equivalent → 0.7
* partially relevant → 0.4
* incorrect → 0.0

---

## Note

Semantic equivalence may require:

* keyword matching OR
* LLM-assisted evaluation (controlled)

---

# 4. Recommendation Scoring

## Fields Evaluated

* `quick_fix` — presence and appropriateness for the diagnosed root cause
* `recommended_actions[]` — relevance of actions to the diagnosed cause and affected layer
* `rollback_option` — presence when ground truth indicates a deployment regression

## Rules

* all recommended actions relevant to root cause AND quick_fix correct → 1.0
* recommended actions partially relevant (right domain, wrong specifics) → 0.5
* recommended actions irrelevant or contradict the diagnosis → 0.0

## Rollback Bonus

Ground truth `resolution_class` (from `ground_truth.schema.json`) is used as the reference target:

* `rollback_option` present when ground truth `resolution_class = rollback` → +0.1 (capped at 1.0)
* `rollback_option` absent when ground truth `resolution_class = rollback` → −0.1

---

# 5. Routing Scoring

## Fields Evaluated

* target_team
* escalation_level

## Rules

* exact match → 1.0
* correct team, wrong escalation → 0.5
* incorrect → 0.0

---

# 6. Confidence Calibration (Advanced)

Evaluate whether:

```
high confidence → correct prediction
low confidence → uncertain prediction
```

Penalty:

* high confidence + wrong → negative adjustment

---

# 7. Final Score Aggregation

Per incident:

```
overall_score =
  w1 * classification +
  w2 * diagnosis +
  w3 * recommendation +
  w4 * routing
```

Example weights:

* classification: 0.3
* diagnosis: 0.3
* recommendation: 0.2
* routing: 0.2

---

# 8. Dataset-Level Metrics

Compute:

* mean score
* median score
* per-agent accuracy
* failure rate

---

# 9. Failure Conditions

Immediate failure if:

* schema violation
* missing required output
* null critical field

These override scoring.

---

# 10. Reporting Format

Example:

```
Incident ID: INC-001
Classification: 1.0
Diagnosis: 0.7
Recommendation: 1.0
Routing: 0.5
Overall: 0.82
```

---

# 11. Key Principles

* scoring must be transparent
* scoring must be reproducible
* scoring must reflect real-world correctness

---

# 12. Future Extensions

* weighted penalties for critical failures
* cost-aware scoring (token usage vs accuracy)
* time-to-resolution scoring

---

# Final Principle

> What you measure defines how the system evolves.
