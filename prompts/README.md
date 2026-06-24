# Prompts — Incident Triage System

This directory contains all LLM prompts used by the triage agents. Per constitution §9: prompts are version-controlled, inspectable, and the canonical source of agent reasoning logic.

---

## Structure

```
prompts/
├── README.md                          ← this file
├── classification_agent_v1.txt        ← Classification Agent system prompt
├── diagnosis_agent_v1.txt             ← Diagnosis Agent system prompt
├── recommendation_agent_v1.txt        ← Recommendation Agent system prompt
├── routing_agent_v1.txt               ← Routing Agent system prompt
└── shared/
    ├── schema_enforcement.txt         ← Shared instruction block for schema compliance
    └── uncertainty_handling.txt       ← Shared instruction block for low-confidence/sparse-signal cases
```

---

## Versioning Rules

- Prompt files follow `{agent_name}_v{N}.txt` naming. `v1` is the baseline.
- **Increment the version number** for any change that affects agent output format, scoring criteria, or HITL trigger conditions. Do not edit in-place if an evaluation baseline exists against the current version.
- **Do not increment** for whitespace, comment, or example edits that do not change reasoning instructions.
- When a new version is created, keep the previous version file — do not delete it. This allows regression comparison.

---

## Prompt Structure (per agent)

Each prompt file contains three sections, separated by `---`:

```
[ROLE]
One paragraph describing the agent's purpose and decision authority.

[CONSTRAINTS]
Bullet list of non-negotiable rules (derived from constitution.md and quirks.md).
Include all relevant quirks by reference (Q-001, Q-002, etc.).

[OUTPUT FORMAT]
JSON schema reference + example of a valid output.
Instruct the model to output ONLY the JSON object — no preamble, no explanation.
```

---

## Shared Blocks

Shared instruction blocks in `prompts/shared/` are inserted into each agent prompt at build time. Do not duplicate shared logic across individual prompt files — reference the shared block and include it verbatim in the final assembled prompt.

- **schema_enforcement.txt** — Instructs the model to produce only valid JSON, never free-form text, and to flag validation issues explicitly.
- **uncertainty_handling.txt** — Instructs the model on low-confidence handling: populate `unknowns`, set `confidence` accurately, never hallucinate metrics or signal values.

---

## Temperature Setting

All agents use `temperature=0`. See constitution §3 (Deterministic Execution) for rationale. If you need to experiment with higher temperatures during development, do so in a named experiment branch and document the results before merging.

---

## Evaluation Link

Prompt versions are linked to evaluation runs. When an evaluation run is executed (Phase 5+), the prompt version used must be recorded in the evaluation report. This enables prompt regression analysis: if a new prompt version degrades accuracy below CI thresholds, the prior version can be restored.
