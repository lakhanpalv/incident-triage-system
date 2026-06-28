# CONVENTIONS.md — Incident Triage System Code Conventions

**Spec:** incident-triage-system
**Traces To:** CDR-002 item (5), TASK-002
**Enforced By:** TC-207 (static analysis CI gate)

---

## TRACE Comment Format (CDR-002 item 5)

TRACE comments are the traceability spine of this codebase. They link every file and every public function back to requirements (FR-XXX), tasks (TASK-XXX), and test cases (TC-XXX).

### Rule 1: File-Level TRACE (mandatory for every `.py` file in `src/`)

Every `.py` file under `src/` MUST carry at least one `# TRACE:` comment at the **top of the file**, before any imports or class definitions.

**Format:**

```python
# TRACE: FR-XXX, TASK-XXX, TC-XXX
```

Multiple FR/TC/TASK references may appear on one line (comma-separated) or on multiple consecutive TRACE lines:

```python
# TRACE: FR-006, FR-007, FR-008, TASK-021, TC-010, TC-013
```

**Placement:** The TRACE block must appear as one of the first non-blank, non-shebang lines — before imports. Module-level docstrings may appear above or below; both orderings are accepted. However, the TRACE comment must appear before any `import` or `from` statement.

### Rule 2: Function-Level TRACE (mandatory for every public function)

Every **public function** (i.e., any `def` whose name does NOT start with an underscore `_`) must carry a `# TRACE:` comment **immediately above the `def` statement** — meaning the line directly preceding `def`, with no blank lines between the TRACE comment and `def`.

**Format:**

```python
# TRACE: FR-XXX, TASK-XXX, TC-XXX
def my_public_function(arg: SomeType) -> ReturnType:
    ...
```

If a docstring is present, the TRACE comment goes immediately before `def`, and the docstring goes inside the function body:

```python
# TRACE: FR-033, TASK-033, TC-090
def runtime_handle_incident(context: DurableOrchestrationContext) -> DecisionRecord:
    """
    Sole Durable Functions orchestrator. Owns all state transitions.
    ...
    """
    ...
```

Private helpers (name starts with `_`) are exempt from the function-level TRACE requirement, but encouraged.

---

## TC-207 Static Analysis Check

TC-207 is a CI gate test that performs static analysis over the `src/` directory tree to enforce compliance with this convention. It runs as part of the standard `pytest` suite.

**What TC-207 validates:**

1. **File-level TRACE present** — every `.py` file in `src/` contains at least one `# TRACE:` line before the first `import` statement.
2. **Function-level TRACE present** — every public `def` in `src/` is immediately preceded (no blank lines) by a `# TRACE:` line.
3. **Non-empty TRACE references** — TRACE lines are not blank after the `# TRACE:` prefix (e.g., `# TRACE: ` alone is invalid).

**What TC-207 does NOT validate:**

- Whether the referenced IDs (FR-XXX, TASK-XXX, TC-XXX) actually exist in the artifact files — that is a separate human review concern.
- TRACE compliance in `tests/` directory files (encouraged but not enforced by TC-207).
- Private helper functions (underscore-prefixed).

**Implementation:** TC-207 is implemented in `tests/schemas/test_trace_conventions.py` using `ast.parse()` and `pathlib.Path` traversal — no subprocess grep needed.

---

## Compliant File Example

```python
# TRACE: FR-006, FR-007, FR-036, TASK-021, TC-010, TC-013, TC-020

"""
Classification agent — classifies incident severity, urgency, and category.

All inputs are IncidentRecord Pydantic models. All outputs are ClassificationResult
Pydantic models validated before return.
"""

from __future__ import annotations

import yaml
from pydantic import ValidationError

from src.schemas.incident import IncidentRecord
from src.schemas.classification import ClassificationResult
from src.llm.client import LLMClientProtocol


# TRACE: FR-006, FR-036, TASK-021, TC-010, TC-020
def run(input: IncidentRecord, llm_client: LLMClientProtocol) -> ClassificationResult:
    """
    Classify an incident into severity, urgency, and category.

    Args:
        input: Validated incident record.
        llm_client: Injected LLM client (MockLLMClient in tests, AzureOpenAIClient in prod).

    Returns:
        ClassificationResult validated against the classification schema.
    """
    ...
```

---

## Non-Compliant File Examples (will FAIL TC-207)

**Missing file-level TRACE:**

```python
# Bad: no TRACE comment before imports

import yaml
from src.schemas.incident import IncidentRecord

def run(input: IncidentRecord) -> dict:   # also missing function-level TRACE
    ...
```

**TRACE present but not immediately before `def` (blank line breaks the requirement):**

```python
# TRACE: FR-006, TASK-021, TC-010

                                          # Bad: blank line between TRACE and def
def run(input: IncidentRecord) -> ClassificationResult:
    ...
```

**TRACE comment is empty:**

```python
# TRACE:                                  # Bad: no references after the prefix

def run(input: IncidentRecord) -> ClassificationResult:
    ...
```

---

## Enforcement Policy for Test Stub Tasks

All test stub tasks (TASK-020, TASK-022, TASK-024, TASK-026 and any subsequent test stub tasks) must follow this CONVENTIONS.md before those tasks are considered complete.

Specifically, Maia MUST read this file before generating any test stub file. Every test stub file under `tests/` should carry a file-level TRACE comment at the top referencing the relevant TC-XXX and FR-XXX identifiers even though TC-207 does not enforce it in `tests/` — it is required by the CDR-002 item (5) acceptance criteria for each test stub task.

---

## Quick Reference

| Requirement | Location | Format |
|---|---|---|
| File-level TRACE | Before first `import` in every `src/` `.py` file | `# TRACE: FR-XXX, TASK-XXX, TC-XXX` |
| Function-level TRACE | Line immediately above every public `def` | `# TRACE: FR-XXX, TASK-XXX, TC-XXX` |
| CI enforcement | TC-207 in `tests/schemas/test_trace_conventions.py` | Static analysis via `ast.parse()` |
| CDR reference | CDR-002 item (5) | `.myArchitecture/specs/incident-triage-system/` |
