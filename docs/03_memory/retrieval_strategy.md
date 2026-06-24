# Memory & Retrieval Strategy (Phase 9 — Future Capability)

> **Scope notice:** Memory and retrieval is a **Phase 9 optional capability**.
> It is NOT an input to any Phase 3 agent. The Diagnosis Agent in Phase 3 operates
> solely on the incident signals and classification output — no historical memory.
>
> This document describes the target design for when episodic and semantic memory
> is introduced. Do not implement any part of this until Phase 9 is reached and
> the core pipeline (Phases 1–8) is stable and evaluated.

---

# Memory & Retrieval Strategy

## Memory Layers

### 1. Short-Term Context
- Active incident context
- Current signals

---

### 2. Episodic Memory
- Past incidents
- Resolutions
- Similarity matching for reuse

---

### 3. Semantic Memory
- Runbooks
- Known failure patterns
- Service topology knowledge

---

## Retrieval Strategy

- Hybrid retrieval (keyword + embedding)
- Incident similarity scoring
- Service-based filtering
- Time-decay weighting for relevance

---

## Key Principle

Memory is not passive storage.

It is an active contributor to decision-making.