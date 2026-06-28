# TRACE: FR-030, BR-005, BR-006, TC-080, TC-081, TC-082, TC-083, TC-084, TASK-029

"""
Priority computation — deterministic 16-cell matrix (FR-030).

Orchestrator-owned: no agent imports, no Azure SDK imports.
Priority is computed from severity x urgency AFTER classification and
non-production cap are applied (BR-005, BR-006).

CDR-002 compliance:
  - TRACE comments on every file and public function
  - No Azure SDK imports
  - Functions ≤50 lines
  - Cyclomatic complexity ≤10
"""

from __future__ import annotations


# TRACE: FR-030, TC-080, TASK-029 — 16-cell deterministic priority matrix
# Key: (SeverityLevel.value, UrgencyLevel.value) → priority string
_PRIORITY_MATRIX: dict[tuple[str, str], str] = {
    ("Sev0", "Critical"): "P1",
    ("Sev0", "High"):     "P1",
    ("Sev0", "Medium"):   "P1",
    ("Sev0", "Low"):      "P1",
    ("Sev1", "Critical"): "P1",
    ("Sev1", "High"):     "P1",
    ("Sev1", "Medium"):   "P2",
    ("Sev1", "Low"):      "P2",
    ("Sev2", "Critical"): "P2",
    ("Sev2", "High"):     "P2",
    ("Sev2", "Medium"):   "P3",
    ("Sev2", "Low"):      "P3",
    ("Sev3", "Critical"): "P3",
    ("Sev3", "High"):     "P4",
    ("Sev3", "Medium"):   "P4",
    ("Sev3", "Low"):      "P4",
}


# TRACE: FR-030, TC-080, TC-082, TC-083, TC-084, TASK-029
def compute_priority(severity: str, urgency: str) -> str:
    """Return the orchestrator priority string (P1–P4) for a severity x urgency pair.

    Uses the 16-cell deterministic matrix defined in FR-030.
    Pure Python — no imports from agent modules (CDR-002, BR-006).

    Args:
        severity: SeverityLevel enum value string (e.g. "Sev0", "Sev1", "Sev2", "Sev3").
        urgency:  UrgencyLevel enum value string (e.g. "Critical", "High", "Medium", "Low").

    Returns:
        Priority string: "P1", "P2", "P3", or "P4".

    Raises:
        KeyError: If (severity, urgency) pair is not in the priority matrix.

    TRACE: FR-030, TC-080, TC-082, TC-083, TC-084, TASK-029.
    """
    key = (severity, urgency)
    if key not in _PRIORITY_MATRIX:
        raise KeyError(
            f"Unknown (severity, urgency) pair: {key!r}. "
            f"Valid severities: Sev0-Sev3. Valid urgencies: Critical, High, Medium, Low."
        )
    return _PRIORITY_MATRIX[key]
