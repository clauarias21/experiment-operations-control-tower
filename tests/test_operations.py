from pathlib import Path

import pandas as pd

from control_tower.mock_api import get_experiment, list_experiments, list_suppliers
from control_tower.operations import (
    REQUIRED_COLUMNS,
    build_daily_brief,
    build_slack_brief,
    calculate_metrics,
    detect_risks,
    normalize_projects,
    onboarding_checklist,
    onboarding_progress,
    validate_projects,
)

ROOT = Path(__file__).parents[1]


def demo() -> pd.DataFrame:
    return pd.read_csv(ROOT / "data" / "demo_projects.csv")


def issue_codes(frame: pd.DataFrame) -> set[str]:
    return set(detect_risks(frame, "2026-07-29")["issue_code"])


def test_demo_schema_is_valid():
    assert validate_projects(demo()) == []
    assert set(REQUIRED_COLUMNS) == set(demo().columns)


def test_validation_reports_missing_columns():
    assert "Missing required columns" in validate_projects(pd.DataFrame({"project_id": ["P1"]}))[0]


def test_validation_rejects_bad_status_and_duplicates():
    frame = demo()
    frame.loc[1, "project_id"] = frame.loc[0, "project_id"]
    frame.loc[2, "status"] = "Mystery"
    errors = " ".join(validate_projects(frame))
    assert "Duplicate project IDs" in errors
    assert "Invalid statuses" in errors


def test_normalization_parses_dates_and_counts():
    result = normalize_projects(demo())
    assert pd.api.types.is_datetime64_any_dtype(result["promised_date"])
    assert pd.api.types.is_numeric_dtype(result["sequence_count"])


def test_material_and_supplier_rules():
    codes = issue_codes(demo())
    assert "TARGET_NOT_ORDERED" in codes
    assert "MATERIAL_AFTER_LAB_SLOT" in codes
    assert "SUPPLIER_BLOCK_HIGH_PRIORITY" in codes


def test_commercial_and_ownership_rules():
    codes = issue_codes(demo())
    assert "QUOTE_UNCONFIRMED" in codes
    assert "INVOICE_FOLLOW_UP" in codes
    assert "MISSING_OWNER" in codes
    assert "NEXT_ACTION_MISSING" in codes


def test_customer_delivery_and_quality_rules():
    codes = issue_codes(demo())
    assert "CUSTOMER_UPDATE_MISSING" in codes
    assert "CUSTOMER_UPDATE_STALE" in codes
    assert "DELIVERY_AT_RISK" in codes or "DELIVERY_OVERDUE" in codes
    assert "DONE_WITHOUT_QC" in codes
    assert "REVIEWER_MISSING" in codes


def test_clean_project_has_no_issues():
    frame = demo().iloc[[3]].copy()
    frame["promised_date"] = "2026-09-30"
    frame["status_since"] = "2026-07-27"
    frame["last_customer_update"] = "2026-07-28"
    assert detect_risks(frame, "2026-07-29").empty


def test_metrics_and_brief_are_deterministic():
    frame = demo()
    risks = detect_risks(frame, "2026-07-29")
    metrics = calculate_metrics(frame, risks)
    assert metrics["Active projects"] == 9
    assert metrics["Critical actions"] > 0
    brief = build_daily_brief(risks, limit=3)
    assert "require attention today" in brief
    assert len(brief.splitlines()) == 4


def test_onboarding_progress_has_bounded_score():
    row = normalize_projects(demo()).iloc[0]
    complete, total = onboarding_progress(row)
    assert 0 <= complete <= total
    assert total == 10
    checklist = onboarding_checklist(row)
    assert len(checklist) == 10
    assert all({"step", "complete", "action"} <= set(item) for item in checklist)


def test_slack_brief_is_copy_ready_and_deduplicates_projects():
    risks = detect_risks(demo(), "2026-07-29")
    message = build_slack_brief(risks, "2026-07-29", limit=3)
    assert "Daily experiment operations brief" in message
    assert "Manager check before stand-up ends" in message
    top_projects = risks.drop_duplicates("project_id").head(3)["project_id"]
    assert all(message.count(project_id) == 1 for project_id in top_projects)


def test_mock_api_accessors():
    frame = normalize_projects(demo())
    assert len(list_experiments(frame)) == len(frame)
    assert get_experiment(frame, "PRJ-014")["customer"] == "HelixForge"
    assert get_experiment(frame, "missing") is None
    assert list_suppliers(frame)
