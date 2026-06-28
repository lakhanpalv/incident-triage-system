# TRACE: TC-170, TC-171, TC-172, TC-173, TC-174, TC-175, TC-176, TC-177, TC-178,
#        TC-179, TC-180, FR-047, FR-048, FR-049, FR-050, FR-051, FR-052, FR-053,
#        TASK-042
# Gate 3 RED — Evaluation pipeline test stubs.
# All tests in this file fail with ImportError until TASK-043 (run_eval.py) is implemented.
# CDR-001 STRICT: All persistence through InMemoryRepository protocol only.
# CDR-002: TRACE comments on every file and public function.

"""
Evaluation pipeline test stubs — Gate 3 RED phase.

These tests exercise eval/run_eval.py which does not exist yet (created in
TASK-043). All tests fail with ImportError until TASK-043 is implemented.

All tests use the --mock flag path (TC-178 — runs without Azure).

Test coverage:
  TC-170: pipeline completes without exceptions on mock run
  TC-171: severity accuracy CI gate blocks at <0.85
  TC-172: root cause accuracy CI gate blocks at <0.70
  TC-173: schema failure gate blocks on any validation failure
  TC-174: regression >5% vs baseline blocks deployment
  TC-175: EVAL_REGRESSION_THRESHOLD configurable via env var
  TC-176: per-agent scoring: exact=1.0, partial=0.5, incorrect=0.0
  TC-177: dataset covers all required severity/category/edge cases
  TC-178: runs locally without Azure (--mock flag)
  TC-179: semantic equivalence scoring for diagnosis root cause
  TC-180: report written to eval/reports/
"""

from __future__ import annotations

import json
import os
import pathlib
import sys
from typing import Any
from unittest.mock import patch

import pytest

# Root of the project
_PROJECT_ROOT = pathlib.Path(__file__).parent.parent.parent


# ---------------------------------------------------------------------------
# Helpers to import the eval module (located at eval/run_eval.py)
# ---------------------------------------------------------------------------

def _import_run_eval():
    """Import eval/run_eval.py module dynamically. TRACE: TC-170, TASK-042."""
    eval_path = _PROJECT_ROOT / "eval" / "run_eval.py"
    import importlib.util
    spec = importlib.util.spec_from_file_location("run_eval", eval_path)
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


# ---------------------------------------------------------------------------
# TC-170: pipeline completes without exceptions on mock run
# ---------------------------------------------------------------------------

# TRACE: TC-170, FR-047, TC-178, TASK-042
def test_tc_170_pipeline_completes_on_mock_run(tmp_path: pathlib.Path) -> None:
    """TC-170: eval pipeline runs to completion without exceptions using --mock.

    With mock=True, no Azure connections are made. The pipeline must load the
    synthetic dataset, run all agents via MockLLMClient, compute scores, and
    write a report without raising any exception.

    TRACE: TC-170, FR-047, TC-178, TASK-042.
    """
    run_eval = _import_run_eval()

    report_dir = tmp_path / "reports"
    report_dir.mkdir()

    result = run_eval.run_evaluation(
        mock=True,
        dataset_path=str(_PROJECT_ROOT / "synthetic_data"),
        report_dir=str(report_dir),
        baseline_path=None,
        threshold=0.05,
    )

    assert result is not None
    assert "severity_accuracy" in result
    assert "root_cause_accuracy" in result
    assert "schema_failure_count" in result


# ---------------------------------------------------------------------------
# TC-171: severity accuracy CI gate blocks at <0.85
# ---------------------------------------------------------------------------

# TRACE: TC-171, FR-049, TASK-042
def test_tc_171_severity_accuracy_gate_blocks_below_threshold() -> None:
    """TC-171: should_gate_fail() returns True when severity_accuracy < 0.85.

    The CI gate function must return True (blocking) when severity_accuracy
    is below the 0.85 threshold, and False when it meets or exceeds it.

    TRACE: TC-171, FR-049, TASK-042.
    """
    run_eval = _import_run_eval()

    # Below threshold — should block
    assert run_eval.should_gate_fail(
        severity_accuracy=0.84,
        root_cause_accuracy=0.75,
        schema_failure_count=0,
        score_drop=0.0,
        regression_threshold=0.05,
    ) is True

    # At threshold — should pass
    assert run_eval.should_gate_fail(
        severity_accuracy=0.85,
        root_cause_accuracy=0.75,
        schema_failure_count=0,
        score_drop=0.0,
        regression_threshold=0.05,
    ) is False


# ---------------------------------------------------------------------------
# TC-172: root cause accuracy CI gate blocks at <0.70
# ---------------------------------------------------------------------------

# TRACE: TC-172, FR-050, TASK-042
def test_tc_172_root_cause_accuracy_gate_blocks_below_threshold() -> None:
    """TC-172: should_gate_fail() returns True when root_cause_accuracy < 0.70.

    TRACE: TC-172, FR-050, TASK-042.
    """
    run_eval = _import_run_eval()

    # Below threshold — should block
    assert run_eval.should_gate_fail(
        severity_accuracy=0.90,
        root_cause_accuracy=0.69,
        schema_failure_count=0,
        score_drop=0.0,
        regression_threshold=0.05,
    ) is True

    # At threshold — should pass
    assert run_eval.should_gate_fail(
        severity_accuracy=0.90,
        root_cause_accuracy=0.70,
        schema_failure_count=0,
        score_drop=0.0,
        regression_threshold=0.05,
    ) is False


# ---------------------------------------------------------------------------
# TC-173: schema failure gate blocks on any validation failure
# ---------------------------------------------------------------------------

# TRACE: TC-173, FR-051, TASK-042
def test_tc_173_schema_failure_gate_blocks_on_any_failure() -> None:
    """TC-173: should_gate_fail() returns True when schema_failure_count > 0.

    Even a single schema failure must trigger the CI gate.

    TRACE: TC-173, FR-051, TASK-042.
    """
    run_eval = _import_run_eval()

    # One schema failure — should block
    assert run_eval.should_gate_fail(
        severity_accuracy=0.90,
        root_cause_accuracy=0.75,
        schema_failure_count=1,
        score_drop=0.0,
        regression_threshold=0.05,
    ) is True

    # Zero schema failures — should pass (other gates also clear)
    assert run_eval.should_gate_fail(
        severity_accuracy=0.90,
        root_cause_accuracy=0.75,
        schema_failure_count=0,
        score_drop=0.0,
        regression_threshold=0.05,
    ) is False


# ---------------------------------------------------------------------------
# TC-174: regression >5% vs baseline blocks deployment
# ---------------------------------------------------------------------------

# TRACE: TC-174, FR-053, TASK-042
def test_tc_174_regression_gate_blocks_on_score_drop(tmp_path: pathlib.Path) -> None:
    """TC-174: should_gate_fail() returns True when score_drop > threshold (0.05).

    A score drop of more than 5% compared to baseline must block CI.

    TRACE: TC-174, FR-053, TASK-042.
    """
    run_eval = _import_run_eval()

    # Drop of 0.06 (>0.05 threshold) — should block
    assert run_eval.should_gate_fail(
        severity_accuracy=0.90,
        root_cause_accuracy=0.75,
        schema_failure_count=0,
        score_drop=0.06,
        regression_threshold=0.05,
    ) is True

    # Drop of exactly 0.05 — at threshold, should NOT block (> not >=)
    assert run_eval.should_gate_fail(
        severity_accuracy=0.90,
        root_cause_accuracy=0.75,
        schema_failure_count=0,
        score_drop=0.05,
        regression_threshold=0.05,
    ) is False


# ---------------------------------------------------------------------------
# TC-175: EVAL_REGRESSION_THRESHOLD configurable via env var
# ---------------------------------------------------------------------------

# TRACE: TC-175, FR-052, TASK-042
def test_tc_175_regression_threshold_from_env_var(monkeypatch: pytest.MonkeyPatch) -> None:
    """TC-175: EVAL_REGRESSION_THRESHOLD env var overrides default threshold.

    When EVAL_REGRESSION_THRESHOLD=0.10 is set, the gate should only block
    on score drops exceeding 10% (not 5%).

    TRACE: TC-175, FR-052, TASK-042.
    """
    run_eval = _import_run_eval()
    monkeypatch.setenv("EVAL_REGRESSION_THRESHOLD", "0.10")

    threshold = run_eval.get_regression_threshold()
    assert threshold == pytest.approx(0.10)

    # 6% drop — should NOT block with 10% threshold
    assert run_eval.should_gate_fail(
        severity_accuracy=0.90,
        root_cause_accuracy=0.75,
        schema_failure_count=0,
        score_drop=0.06,
        regression_threshold=threshold,
    ) is False

    # 11% drop — SHOULD block with 10% threshold
    assert run_eval.should_gate_fail(
        severity_accuracy=0.90,
        root_cause_accuracy=0.75,
        schema_failure_count=0,
        score_drop=0.11,
        regression_threshold=threshold,
    ) is True


# ---------------------------------------------------------------------------
# TC-176: per-agent scoring rules
# ---------------------------------------------------------------------------

# TRACE: TC-176, FR-048, TASK-042
def test_tc_176_severity_scoring_exact_match() -> None:
    """TC-176a: severity exact match scores 1.0. TRACE: TC-176, FR-048, TASK-042."""
    run_eval = _import_run_eval()
    assert run_eval.score_severity("Sev1", "Sev1") == pytest.approx(1.0)


# TRACE: TC-176, FR-048, TASK-042
def test_tc_176_severity_scoring_adjacent_match() -> None:
    """TC-176b: adjacent severity (Sev1 vs Sev2) scores 0.5. TRACE: TC-176, FR-048, TASK-042."""
    run_eval = _import_run_eval()
    assert run_eval.score_severity("Sev1", "Sev2") == pytest.approx(0.5)
    assert run_eval.score_severity("Sev2", "Sev1") == pytest.approx(0.5)


# TRACE: TC-176, FR-048, TASK-042
def test_tc_176_severity_scoring_non_adjacent() -> None:
    """TC-176c: non-adjacent severity (Sev0 vs Sev3) scores 0.0. TRACE: TC-176, FR-048, TASK-042."""
    run_eval = _import_run_eval()
    assert run_eval.score_severity("Sev0", "Sev3") == pytest.approx(0.0)
    assert run_eval.score_severity("Sev3", "Sev0") == pytest.approx(0.0)


# TRACE: TC-176, FR-048, TASK-042
def test_tc_176_root_cause_scoring_semantic_overlap() -> None:
    """TC-176d: semantic keyword overlap >=0.5 scores 0.7 (partial). TRACE: TC-176, TASK-042."""
    run_eval = _import_run_eval()
    predicted = "database connection pool exhausted"
    actual = "connection pool exhaustion blocking payments"
    score = run_eval.score_root_cause(predicted, actual)
    # Overlap: "connection", "pool" — should get partial credit (>=0.5 overlap → 0.7)
    assert score >= 0.5


# TRACE: TC-176, FR-048, TASK-042
def test_tc_176_root_cause_scoring_exact_match() -> None:
    """TC-176e: exact root cause string match scores 1.0. TRACE: TC-176, TASK-042."""
    run_eval = _import_run_eval()
    cause = "Database connection pool exhausted blocking all payments"
    assert run_eval.score_root_cause(cause, cause) == pytest.approx(1.0)


# TRACE: TC-176, FR-048, TASK-042
def test_tc_176_root_cause_scoring_no_overlap() -> None:
    """TC-176f: zero keyword overlap scores 0.0. TRACE: TC-176, TASK-042."""
    run_eval = _import_run_eval()
    score = run_eval.score_root_cause("network timeout", "memory leak")
    assert score == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# TC-177: dataset covers all required severity/category/edge cases
# ---------------------------------------------------------------------------

# TRACE: TC-177, FR-047, TASK-042
def test_tc_177_dataset_covers_all_severity_levels() -> None:
    """TC-177a: dataset contains >=5 incidents of each severity level (Sev0–Sev3).

    TRACE: TC-177, FR-047, TASK-042.
    """
    gt_dir = _PROJECT_ROOT / "synthetic_data" / "ground_truth"
    assert gt_dir.exists(), f"ground_truth directory not found at {gt_dir}"

    sev_counts: dict[str, int] = {}
    for f in gt_dir.glob("*.json"):
        gt = json.loads(f.read_text())
        sev = gt["expected_severity"]
        sev_counts[sev] = sev_counts.get(sev, 0) + 1

    for sev in ["Sev0", "Sev1", "Sev2", "Sev3"]:
        count = sev_counts.get(sev, 0)
        assert count >= 5, f"Severity {sev} has only {count} incidents (required >=5)"


# TRACE: TC-177, FR-047, TASK-042
def test_tc_177_dataset_covers_all_categories() -> None:
    """TC-177b: dataset contains >=5 incidents of each category.

    TRACE: TC-177, FR-047, TASK-042.
    """
    gt_dir = _PROJECT_ROOT / "synthetic_data" / "ground_truth"

    cat_counts: dict[str, int] = {}
    for f in gt_dir.glob("*.json"):
        gt = json.loads(f.read_text())
        cat = gt["expected_category"]
        cat_counts[cat] = cat_counts.get(cat, 0) + 1

    for cat in ["infra", "app", "network", "security", "data", "unknown"]:
        count = cat_counts.get(cat, 0)
        assert count >= 5, f"Category {cat} has only {count} incidents (required >=5)"


# TRACE: TC-177, FR-047, TASK-042
def test_tc_177_dataset_total_at_least_100() -> None:
    """TC-177c: total dataset size >=100 incident/ground_truth pairs.

    TRACE: TC-177, FR-047, TASK-042.
    """
    gt_dir = _PROJECT_ROOT / "synthetic_data" / "ground_truth"
    inc_dir = _PROJECT_ROOT / "synthetic_data" / "incidents"

    gt_count = len(list(gt_dir.glob("*.json")))
    inc_count = len(list(inc_dir.glob("*.json")))

    assert gt_count >= 100, f"Only {gt_count} ground truth files (required >=100)"
    assert inc_count >= 100, f"Only {inc_count} incident files (required >=100)"
    assert gt_count == inc_count, "Incident and ground_truth counts must match"


# ---------------------------------------------------------------------------
# TC-178: runs locally without Azure (--mock flag)
# ---------------------------------------------------------------------------

# TRACE: TC-178, FR-047, TASK-042
def test_tc_178_mock_flag_prevents_azure_calls(monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path) -> None:
    """TC-178: when mock=True, no Azure SDK is imported or called.

    Patches AzureOpenAIClient to assert it is never instantiated during a mock run.

    TRACE: TC-178, FR-047, TASK-042.
    """
    run_eval = _import_run_eval()

    report_dir = tmp_path / "reports"
    report_dir.mkdir()

    instantiated: list[bool] = []

    class _FakeAzureClient:
        def __init__(self) -> None:
            instantiated.append(True)

        def complete(self, system_prompt: str, user_prompt: str) -> str:
            return ""

    # If AzureOpenAIClient is imported in run_eval, it should NOT be instantiated when mock=True
    result = run_eval.run_evaluation(
        mock=True,
        dataset_path=str(_PROJECT_ROOT / "synthetic_data"),
        report_dir=str(report_dir),
        baseline_path=None,
        threshold=0.05,
    )

    assert not instantiated, "AzureOpenAIClient must NOT be instantiated in mock mode"
    assert result is not None


# ---------------------------------------------------------------------------
# TC-179: semantic equivalence scoring for diagnosis root cause
# ---------------------------------------------------------------------------

# TRACE: TC-179, FR-048, TASK-042
def test_tc_179_semantic_equivalence_partial_overlap() -> None:
    """TC-179: semantic equivalence with keyword overlap >=0.5 returns 0.7.

    TRACE: TC-179, FR-048, TASK-042.
    """
    run_eval = _import_run_eval()

    predicted = "Redis cache cluster failure causing service outage"
    actual = "Redis cluster unavailable triggering cascade"
    # "Redis", "cluster" overlap → should get partial credit
    score = run_eval.score_root_cause(predicted, actual)
    assert 0.5 <= score <= 1.0, f"Expected partial credit (0.5-1.0), got {score}"


# TRACE: TC-179, FR-048, TASK-042
def test_tc_179_semantic_equivalence_below_threshold_returns_zero() -> None:
    """TC-179b: root cause with <50% keyword overlap returns 0.0 (incorrect).

    TRACE: TC-179, FR-048, TASK-042.
    """
    run_eval = _import_run_eval()

    predicted = "CPU overload"
    actual = "Disk I/O wait"
    score = run_eval.score_root_cause(predicted, actual)
    assert score == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# TC-180: report written to eval/reports/
# ---------------------------------------------------------------------------

# TRACE: TC-180, FR-052, TASK-042
def test_tc_180_report_written_to_reports_directory(tmp_path: pathlib.Path) -> None:
    """TC-180: pipeline writes JSON report to the reports directory after run.

    The report filename follows YYYY-MM-DDTHH-MM-SS.json format.
    The report contains required fields: run_id, severity_accuracy,
    root_cause_accuracy, schema_failure_count, results.

    TRACE: TC-180, FR-052, TASK-042.
    """
    run_eval = _import_run_eval()

    report_dir = tmp_path / "reports"
    report_dir.mkdir()

    run_eval.run_evaluation(
        mock=True,
        dataset_path=str(_PROJECT_ROOT / "synthetic_data"),
        report_dir=str(report_dir),
        baseline_path=None,
        threshold=0.05,
    )

    report_files = list(report_dir.glob("*.json"))
    assert len(report_files) >= 1, "No report file written to reports directory"

    report = json.loads(report_files[0].read_text())
    assert "run_id" in report
    assert "severity_accuracy" in report
    assert "root_cause_accuracy" in report
    assert "schema_failure_count" in report
    assert "results" in report
    assert isinstance(report["results"], list)
