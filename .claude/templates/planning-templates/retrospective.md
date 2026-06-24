---
id: "retrospective-template"
title: "Sprint Retrospective Template"
version: "1.0"
created_at: "{{currentDate}}"
author: "Soren (Delivery Owner)"
traces_to: "REQ-F-023"
---

<!--
TRACE: REQ-F-023 (Retrospective)
TRACE: TASK-038 (Create retrospective.md and sprint-history.md templates)
TRACE: TC-033, TC-041
-->

# Sprint {{sprintNumber}} Retrospective

**Sprint:** {{sprintNumber}} -- {{sprintTitle}}
**Duration:** {{sprintStartDate}} to {{sprintEndDate}}
**Facilitator:** Soren (Delivery Owner)
**Date:** {{currentDate}}

---

## Sprint Goals

| # | Goal | Status | Notes |
|---|------|--------|-------|
| 1 | {{goal1}} | {{goalStatus}} | {{goalNotes}} |
| 2 | {{goal2}} | {{goalStatus}} | {{goalNotes}} |
| 3 | {{goal3}} | {{goalStatus}} | {{goalNotes}} |

**Goal Status values:** Achieved | Partially Achieved | Missed

---

## Metrics

| Metric | Start of Sprint | End of Sprint | Delta |
|--------|----------------|---------------|-------|
| Active Specs | {{startSpecs}} | {{endSpecs}} | {{deltaSpecs}} |
| Completed Phases | {{startPhases}} | {{endPhases}} | {{deltaPhases}} |
| Story Points Delivered | {{startSP}} | {{endSP}} | +{{deltaSP}} |
| Tokens Consumed | {{startTokens}} | {{endTokens}} | +{{deltaTokens}} |
| Tests | {{startTests}} | {{endTests}} | +{{deltaTests}} |
| Test Coverage | {{startCoverage}}% | {{endCoverage}}% | {{deltaCoverage}}% |
| Decision Records Created | {{startDRs}} | {{endDRs}} | +{{deltaDRs}} |

### Velocity

| Sprint | SP Planned | SP Delivered | Velocity | Trend |
|--------|-----------|-------------|----------|-------|
| {{sprintNumber}} | {{plannedSP}} | {{deliveredSP}} | {{velocity}} | {{trend}} |

**Trend values:** Improving | Stable | Declining

---

## Work Items Completed

| WI | Title | Spec | Phase | SP | Tests Added |
|----|-------|------|-------|----|-------------|
| WI-{{sprintNumber}}.1 | {{workItemTitle}} | {{specSlug}} | {{specPhase}} | {{storyPoints}} | +{{testsAdded}} |
| WI-{{sprintNumber}}.2 | {{workItemTitle}} | {{specSlug}} | {{specPhase}} | {{storyPoints}} | +{{testsAdded}} |

### Work Items NOT Completed (Carried Over)

| WI | Title | Spec | Reason | Carry To |
|----|-------|------|--------|----------|
| WI-{{sprintNumber}}.X | {{workItemTitle}} | {{specSlug}} | {{reason}} | Sprint {{nextSprint}} |

---

## Per-Agent Observations

### Soren (Delivery Owner)

**What Went Well:**
- {{item}}

**What Could Be Improved:**
- {{item}}

**Action Items:**
- {{item}}

### Zoya (Product Manager)

**What Went Well:**
- {{item}}

**What Could Be Improved:**
- {{item}}

**Action Items:**
- {{item}}

### Paulo (Solutions Architect)

**What Went Well:**
- {{item}}

**What Could Be Improved:**
- {{item}}

**Action Items:**
- {{item}}

### Axel (Software Engineer)

**What Went Well:**
- {{item}}

**What Could Be Improved:**
- {{item}}

**Action Items:**
- {{item}}

### Maia (Quality Manager)

**What Went Well:**
- {{item}}

**What Could Be Improved:**
- {{item}}

**Action Items:**
- {{item}}

### Nora (UX Designer)

**What Went Well:**
- {{item}}

**What Could Be Improved:**
- {{item}}

**Action Items:**
- {{item}}

### Enzo (Code Archaeologist)

**What Went Well:**
- {{item}}

**What Could Be Improved:**
- {{item}}

**Action Items:**
- {{item}}

### Lina (Operations)

**What Went Well:**
- {{item}}

**What Could Be Improved:**
- {{item}}

**Action Items:**
- {{item}}

### myArchitecture (Orchestrator)

**What Went Well:**
- {{item}}

**What Could Be Improved:**
- {{item}}

**Action Items:**
- {{item}}

---

## Cross-Agent Observations

{{crossAgentPatterns}}

Patterns that span multiple agents -- handoff quality, collaboration triggers, tool effectiveness, context management, session lifecycle compliance.

---

## Action Items

| # | Action | Owner (Agent) | Target Sprint | Priority | Status |
|---|--------|--------------|---------------|----------|--------|
| 1 | {{action}} | {{agentName}} | Sprint {{targetSprint}} | {{priority}} | Open |
| 2 | {{action}} | {{agentName}} | Sprint {{targetSprint}} | {{priority}} | Open |

**Priority values:** Critical | High | Medium | Low
**Status values:** Open | In Progress | Complete | Deferred

---

## Lessons Learned

1. **{{lessonTitle}}**: {{lessonDescription}}
2. **{{lessonTitle}}**: {{lessonDescription}}

---

## Sprint Rating

| Dimension | Rating (1-5) | Notes |
|-----------|-------------|-------|
| Goal Delivery | {{rating}}/5 | {{notes}} |
| Code Quality | {{rating}}/5 | {{notes}} |
| Test Coverage | {{rating}}/5 | {{notes}} |
| Documentation | {{rating}}/5 | {{notes}} |
| Collaboration | {{rating}}/5 | {{notes}} |
| Estimation Accuracy | {{rating}}/5 | {{notes}} |
| **Overall** | **{{overallRating}}/5** | |

---

## Estimation Accuracy Review

| Spec | Phase | Planned SP | Actual SP | Variance | Notes |
|------|-------|-----------|-----------|----------|-------|
| {{specSlug}} | {{phase}} | {{plannedSP}} | {{actualSP}} | {{variance}}% | {{notes}} |

---

_Sprint {{sprintNumber}} retrospective complete. Lessons captured. SPRINT_HISTORY.md updated._
