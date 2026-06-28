# TRACE: FR-030, FR-031, FS-006, TC-080, TC-081, TC-082, TC-083, TC-084, TASK-028

"""
Priority computation test stubs — Gate 3 RED phase.

These tests exercise src.orchestrator.priority.compute_priority(), which does
not exist yet (created in TASK-029). All tests fail with ImportError until
TASK-029 is implemented.

16-cell priority matrix (FR-030):
  Sev0 x {Critical, High, Medium, Low} → P1, P1, P1, P1
  Sev1 x {Critical, High, Medium, Low} → P1, P1, P2, P2
  Sev2 x {Critical, High, Medium, Low} → P2, P2, P3, P3
  Sev3 x {Critical, High, Medium, Low} → P3, P4, P4, P4

Test coverage:
  TC-080: all 16 priority matrix cells enumerated
  TC-081: no priority field in agent schemas (static analysis)
  TC-082: priority computed by orchestrator, not agents
  TC-083: non-prod cap Sev3+Low → P4
  TC-084: classification fallback Sev1+High → P1
"""

from __future__ import annotations

import subprocess
import sys


# ---------------------------------------------------------------------------
# TC-080: all 16 priority matrix cells
# ---------------------------------------------------------------------------

# TRACE: TC-080, FR-030, TASK-028
def test_tc_080_all_16_priority_matrix_cells():
    """compute_priority must return correct result for all 16 Severity x Urgency cells."""
    from src.orchestrator.priority import compute_priority  # ImportError = RED

    expected: dict[tuple[str, str], str] = {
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
    for (severity, urgency), expected_priority in expected.items():
        result = compute_priority(severity, urgency)
        assert result == expected_priority, (
            f"compute_priority({severity!r}, {urgency!r}) = {result!r}, "
            f"expected {expected_priority!r}"
        )


# ---------------------------------------------------------------------------
# TC-081: no priority field in agent schemas (static analysis via subprocess)
# ---------------------------------------------------------------------------

# TRACE: TC-081, FR-030, TASK-028
def test_tc_081_no_priority_field_in_agent_schemas():
    """
    Static analysis: src/schemas/ must NOT define a 'priority' field.
    Priority is orchestrator-only (FR-030, CDR-002).
    Implemented as subprocess grep to check at the source level.
    TRACE: TC-081, FR-030, TASK-028.
    """
    # Run grep for `priority` as a typed field name (excluding comments and known Priority enum)
    # We allow the Priority class definition itself (it's in decision.py, not in agent schema files)
    # We check that classification.py, diagnosis.py, recommendation.py, routing.py do NOT define priority
    result = subprocess.run(
        [
            sys.executable, "-c",
            (
                "import pathlib, re, sys\n"
                "schema_dir = pathlib.Path('src/schemas')\n"
                "# Agent schemas that must NOT define an incident priority (P1-P4) field.\n"
                "# Note: RemediationAction.priority (ActionPriority enum) is OK — it is\n"
                "# action priority (high/medium/low), not incident priority (P1/P2/P3/P4).\n"
                "agent_schemas = ['classification.py', 'diagnosis.py', 'recommendation.py', 'routing.py', 'incident.py']\n"
                "violations = []\n"
                "for fname in agent_schemas:\n"
                "    path = schema_dir / fname\n"
                "    if path.exists():\n"
                "        for i, line in enumerate(path.read_text().splitlines(), 1):\n"
                "            # Match 'priority: <Type>' field on a Pydantic model (4-space indent)\n"
                "            if re.search(r'^    priority\\s*:', line) and not line.strip().startswith('#'):\n"
                "                # Exclude RemediationAction.priority (ActionPriority) — that is\n"
                "                # action priority, not incident priority (P1-P4).\n"
                "                if 'ActionPriority' not in line:\n"
                "                    violations.append(f'{fname}:{i}: {line.rstrip()}')\n"
                "if violations:\n"
                "    print('VIOLATION - incident priority field found in agent schema:', violations)\n"
                "    sys.exit(1)\n"
                "else:\n"
                "    print('OK - no incident priority field in agent schemas')\n"
                "    sys.exit(0)\n"
            ),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, (
        f"Priority field found in agent schemas (must not exist):\n{result.stdout}"
    )


# ---------------------------------------------------------------------------
# TC-082: priority computed by orchestrator, not agents
# ---------------------------------------------------------------------------

# TRACE: TC-082, FR-030, TASK-028
def test_tc_082_priority_computed_by_orchestrator_not_agents():
    """
    compute_priority is imported from src.orchestrator.priority, not from any agent module.
    This confirms the orchestrator owns priority computation (FR-030).
    TRACE: TC-082, FR-030, TASK-028.
    """
    from src.orchestrator.priority import compute_priority  # ImportError = RED

    # Priority module must not import from any agent
    result = subprocess.run(
        [
            sys.executable, "-c",
            (
                "import ast, pathlib, sys\n"
                "path = pathlib.Path('src/orchestrator/priority.py')\n"
                "if not path.exists():\n"
                "    print('NOT FOUND'); sys.exit(1)\n"
                "tree = ast.parse(path.read_text())\n"
                "agent_imports = []\n"
                "for node in ast.walk(tree):\n"
                "    if isinstance(node, (ast.Import, ast.ImportFrom)):\n"
                "        mod = getattr(node, 'module', '') or ''\n"
                "        if 'agents' in mod:\n"
                "            agent_imports.append(mod)\n"
                "if agent_imports:\n"
                "    print('VIOLATION - priority.py imports from agents:', agent_imports); sys.exit(1)\n"
                "else:\n"
                "    print('OK - priority.py has no agent imports'); sys.exit(0)\n"
            ),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, (
        f"priority.py must not import from agent modules:\n{result.stdout}"
    )

    # Confirm function is callable and pure
    result_val = compute_priority("Sev1", "High")
    assert result_val == "P1"


# ---------------------------------------------------------------------------
# TC-083: non-prod cap Sev3+Low → P4
# ---------------------------------------------------------------------------

# TRACE: TC-083, FR-030, TASK-028
def test_tc_083_nonprod_cap_sev3_low_p4():
    """After non-prod cap, Sev3+Low must compute P4 via compute_priority."""
    from src.orchestrator.priority import compute_priority  # ImportError = RED

    result = compute_priority("Sev3", "Low")
    assert result == "P4", f"Expected P4 for Sev3+Low, got {result!r}"


# ---------------------------------------------------------------------------
# TC-084: classification fallback Sev1+High → P1
# ---------------------------------------------------------------------------

# TRACE: TC-084, FR-030, TASK-028
def test_tc_084_classification_fallback_sev1_high_p1():
    """Classification fallback result is Sev1+High — compute_priority must return P1."""
    from src.orchestrator.priority import compute_priority  # ImportError = RED

    result = compute_priority("Sev1", "High")
    assert result == "P1", f"Expected P1 for Sev1+High, got {result!r}"
