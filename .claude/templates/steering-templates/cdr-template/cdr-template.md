---
id: CDR-{{id}}
title: "{{title}}"
tier: 3
status: proposed
date: {{date}}
version: "1.0"
enforcement_level: recommended   # strict | recommended | optional
deciders: []
traces: []
related_pdr: []
related_adr: []
tags: []
---

<!--
CDR — Context Decision Record (DDE Tier 3)

DDE Innovation: Decision records designed FOR machines, not just humans.
Purpose: Guide AI/LLM behavior in token-efficient, machine-queryable format.
Enable automated compliance checking by agents at session start.

Format contract:
  - The LLM-CONTEXT block below is machine-parseable YAML (strict structure)
  - Agents READ this block to apply enforcement without reading full prose sections
  - enforcement_level: strict = BLOCKING (agents cannot proceed if violated)
  - enforcement_level: recommended = Best practice (agents warn, not block)
  - enforcement_level: optional = Informational (agents note but do not enforce)
-->

## LLM-CONTEXT

```yaml
# CDR-{{id}} — LLM-CONTEXT (machine-parseable)
# Agents: read this block FIRST. Apply constraints before reading prose sections.
enforcement_level: recommended   # strict | recommended | optional
decision_summary: "{{decision_summary}}"
impact: project                  # team | project | global
domain: []                       # agent-behavior | automation | tdd | traceability | gates | patterns
LLM-CONTEXT:
  must_use:
    - "{{must_use_rule_1}}"
    - "{{must_use_rule_2}}"
  must_not:
    - "{{must_not_rule_1}}"
    - "{{must_not_rule_2}}"
  on_fail: warn                  # block | warn | log
```

---

## Context

<!-- What problem, constraint, or AI behavior pattern necessitates this decision? -->
<!-- Keep concise — this section is for human readers. The LLM-CONTEXT block above is for agents. -->

## Decision

<!-- State the context decision clearly in one or two sentences. -->

## Scope

<!-- Who and what is affected: which agents, which phases, which spec types. -->

## Constraints & Rules

<!--
  Detailed constraints that expand on the LLM-CONTEXT must_use / must_not rules.
  Agents may read this section when they need implementation detail beyond the YAML block.
-->

## AI / Agent Implications

<!--
  How does this decision change agent behavior?
  - Which agents are affected (Soren, Paulo, Axel, Maia, Nora, Zoya, Enzo, Lina)?
  - At which phase / workflow step does this apply?
  - What is the agent expected to do differently?
-->

## Exceptions

<!-- Allowed exceptions. Under what conditions may the constraint be relaxed? -->

## Related Decisions

<!-- Links to related ADRs and PDRs (if any) -->

## Validation

<!-- How is compliance with this CDR verified? What must be monitored? -->
