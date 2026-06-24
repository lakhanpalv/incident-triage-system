# Synthetic Incident Generator — Specification

## Purpose

The Synthetic Incident Generator creates realistic, structured, and adversarial incident scenarios to:

- Validate agent correctness
- Stress-test failure modes
- Evaluate classification, diagnosis, recommendation, and routing agents
- Support regression testing in CI/CD pipelines
- Simulate rare and high-severity production failures

---

## Core Principle

> Synthetic data must simulate *operational reality*, not toy examples.

This means:
- Partial information
- Noisy logs
- Conflicting signals
- Ambiguous symptoms
- Time-based escalation patterns

---

## Input Space Model

Synthetic incidents are generated from a structured parameter space:

### 1. Service Domain

- payment systems
- authentication services
- API gateways
- databases
- messaging systems
- frontend delivery systems

---

### 2. Failure Type Taxonomy

Each incident is derived from one or more failure classes:

- resource exhaustion (CPU, memory, connection pools)
- deployment regression
- dependency outage
- network latency / partition
- configuration drift
- data corruption
- traffic spikes / load anomalies
- partial regional outages

---

### 3. Severity Model

Ground truth severity is assigned using deterministic rules based on service impact and outage scope. Use Sev0–Sev3 labels in all ground truth records (not P1–P4, which are Priority — a derived orchestrator output).

| Severity | Criteria |
|---|---|
| Sev0 | Complete service outage, data loss, active security breach |
| Sev1 | Major functionality degraded, significant user impact, revenue path affected |
| Sev2 | Partial degradation, workaround available |
| Sev3 | Minor or informational, no direct user impact |

Non-production environments (dev, staging, qa, loadtest): cap ground truth severity at **Sev3** regardless of signal intensity.

---

### 4. Signal Generation Model

Each incident generates:

#### Logs
- structured + semi-structured logs
- error messages with variability
- occasional misleading entries

#### Metrics
- error rate
- latency percentiles
- throughput shifts
- saturation indicators

#### Traces (optional)
- partial request traces
- missing spans (intentional noise)

---

### 5. Noise Injection Layer

To simulate real-world ambiguity:

- 10–30% missing logs
- delayed metric updates
- irrelevant error messages
- duplicate or conflicting signals
- stale cached metrics

---

## Generator Architecture

### Stage 1 — Scenario Sampling

Select:

```text
(service domain × failure type × severity × region × load condition)