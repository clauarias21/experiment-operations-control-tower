"""Deterministic validation, risk detection, and reporting."""

from __future__ import annotations

import pandas as pd

ALLOWED_STATUSES = [
    "Draft",
    "WaitingForConfirmation",
    "QuoteSent",
    "WaitingForMaterials",
    "InQueue",
    "InProduction",
    "DataAnalysis",
    "InReview",
    "Done",
    "Canceled",
]
EXPERIMENT_TYPES = {"screening", "affinity", "expression", "thermostability"}
REQUIRED_COLUMNS = [
    "project_id",
    "customer",
    "experiment_type",
    "target",
    "sequence_count",
    "status",
    "owner",
    "submission_date",
    "promised_date",
    "quote_status",
    "invoice_status",
    "target_supplier",
    "target_order_status",
    "target_eta",
    "reagents_ready",
    "lab_slot",
    "data_qc_status",
    "last_customer_update",
    "priority",
    "notes",
    "status_since",
    "reviewer",
    "next_action",
]
DATE_COLUMNS = [
    "submission_date",
    "promised_date",
    "target_eta",
    "lab_slot",
    "last_customer_update",
    "status_since",
]
TERMINAL_STATUSES = {"Done", "Canceled"}
STATUS_LIMITS = {
    "Draft": 5,
    "WaitingForConfirmation": 4,
    "QuoteSent": 5,
    "WaitingForMaterials": 10,
    "InQueue": 5,
    "InProduction": 8,
    "DataAnalysis": 4,
    "InReview": 3,
}
SEVERITY_WEIGHT = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}


def normalize_projects(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a normalized copy without silently inventing missing columns."""
    df = frame.copy()
    df.columns = [str(column).strip() for column in df.columns]
    for column in DATE_COLUMNS:
        if column in df:
            df[column] = pd.to_datetime(df[column], errors="coerce").dt.normalize()
    if "sequence_count" in df:
        df["sequence_count"] = pd.to_numeric(df["sequence_count"], errors="coerce")
    for column in df.select_dtypes(include="object"):
        df[column] = df[column].fillna("").astype(str).str.strip()
    return df


def validate_projects(frame: pd.DataFrame) -> list[str]:
    """Return human-readable structural errors."""
    errors: list[str] = []
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        return [f"Missing required columns: {', '.join(missing)}"]
    df = normalize_projects(frame)
    if df["project_id"].eq("").any():
        errors.append("Every row needs a project_id.")
    duplicates = df.loc[df["project_id"].duplicated(keep=False), "project_id"].unique()
    if len(duplicates):
        errors.append(f"Duplicate project IDs: {', '.join(duplicates)}")
    invalid_statuses = sorted(set(df["status"]) - set(ALLOWED_STATUSES))
    if invalid_statuses:
        errors.append(f"Invalid statuses: {', '.join(invalid_statuses)}")
    invalid_types = sorted(set(df["experiment_type"]) - EXPERIMENT_TYPES)
    if invalid_types:
        errors.append(f"Invalid experiment types: {', '.join(invalid_types)}")
    for column in ["submission_date", "promised_date", "status_since"]:
        if df[column].isna().any():
            errors.append(f"Column {column} contains missing or invalid dates.")
    if df["sequence_count"].isna().any() or (df["sequence_count"] < 1).any():
        errors.append("sequence_count must contain positive numbers.")
    return errors


def _issue(
    row: pd.Series,
    code: str,
    severity: str,
    explanation: str,
    action: str,
) -> dict[str, object]:
    return {
        "project_id": row["project_id"],
        "customer": row["customer"],
        "issue_code": code,
        "severity": severity,
        "explanation": explanation,
        "recommended_action": action,
        "owner": row["owner"],
        "promised_date": row["promised_date"],
    }


def detect_risks(frame: pd.DataFrame, today: object | None = None) -> pd.DataFrame:
    """Evaluate transparent operational rules and rank resulting issues."""
    df = normalize_projects(frame)
    now = pd.Timestamp(today or pd.Timestamp.today()).normalize()
    issues: list[dict[str, object]] = []
    active = df[~df["status"].isin(TERMINAL_STATUSES)]

    for _, row in df.iterrows():
        status = row["status"]
        priority = row["priority"].lower()
        high = priority in {"high", "critical"}
        quote = row["quote_status"].lower()
        invoice = row["invoice_status"].lower()
        order = row["target_order_status"].lower()
        qc = row["data_qc_status"].lower()

        if status not in {"Draft", "WaitingForConfirmation", "Canceled"} and quote not in {
            "confirmed",
            "not required",
        }:
            issues.append(_issue(row, "QUOTE_UNCONFIRMED", "High", "Project progressed without a confirmed quote.", "Confirm the quote before further execution."))
        if invoice in {"overdue", "action required", "missing"}:
            issues.append(_issue(row, "INVOICE_FOLLOW_UP", "High" if invoice == "overdue" else "Medium", f"Invoice status is {row['invoice_status']}.", "Coordinate finance follow-up with the customer."))
        if status == "WaitingForMaterials" and row["target"] and order in {"", "not ordered"}:
            issues.append(_issue(row, "TARGET_NOT_ORDERED", "High", "Required target antigen has not been ordered.", "Place or confirm the target order."))
        if pd.notna(row["target_eta"]) and pd.notna(row["lab_slot"]) and row["target_eta"] > row["lab_slot"]:
            issues.append(_issue(row, "MATERIAL_AFTER_LAB_SLOT", "Critical" if high else "High", "Target ETA falls after the scheduled lab slot.", "Expedite material or reschedule the lab slot."))
        if status in STATUS_LIMITS and pd.notna(row["status_since"]):
            age = (now - row["status_since"]).days
            if age > STATUS_LIMITS[status]:
                issues.append(_issue(row, "STATUS_STALLED", "High" if high else "Medium", f"Project has spent {age} days in {status}.", "Confirm blocker and assign a dated next step."))
        if status not in TERMINAL_STATUSES and pd.notna(row["promised_date"]):
            days_left = (row["promised_date"] - now).days
            if days_left < 0:
                issues.append(_issue(row, "DELIVERY_OVERDUE", "Critical", f"Promised date passed {-days_left} days ago.", "Escalate and send a revised customer update today."))
            elif days_left <= 5 and status not in {"DataAnalysis", "InReview"}:
                issues.append(_issue(row, "DELIVERY_AT_RISK", "High", f"Only {days_left} days remain before delivery.", "Review the critical path and recovery options."))
        if status not in TERMINAL_STATUSES and not row["owner"]:
            issues.append(_issue(row, "MISSING_OWNER", "High", "No project owner is assigned.", "Assign an accountable project owner."))
        if status not in TERMINAL_STATUSES:
            if pd.isna(row["last_customer_update"]):
                issues.append(_issue(row, "CUSTOMER_UPDATE_MISSING", "Medium", "No customer update date is recorded.", "Send and log a customer update."))
            elif (now - row["last_customer_update"]).days > 7:
                issues.append(_issue(row, "CUSTOMER_UPDATE_STALE", "Medium", "Customer has not been updated in more than seven days.", "Send a concise status update."))
        supplier_block = status == "WaitingForMaterials" and order in {"delayed", "backordered", "not ordered"}
        if high and supplier_block:
            issues.append(_issue(row, "SUPPLIER_BLOCK_HIGH_PRIORITY", "Critical", "High-priority work is blocked by material supply.", "Escalate with supplier and identify a fallback."))
        if status == "Done" and qc not in {"approved", "passed"}:
            issues.append(_issue(row, "DONE_WITHOUT_QC", "Critical", "Project is Done without approved QC.", "Hold delivery and obtain QC approval."))
        if status not in TERMINAL_STATUSES and not row["next_action"]:
            issues.append(_issue(row, "NEXT_ACTION_MISSING", "High", "No next action is defined.", "Assign a concrete next action and due date."))
        if status == "InReview" and not row["reviewer"]:
            issues.append(_issue(row, "REVIEWER_MISSING", "High", "Final review has no assigned reviewer.", "Assign a reviewer today."))

    columns = [
        "project_id",
        "customer",
        "issue_code",
        "severity",
        "explanation",
        "recommended_action",
        "owner",
        "promised_date",
        "priority_score",
    ]
    if not issues:
        return pd.DataFrame(columns=columns)
    result = pd.DataFrame(issues)
    result["priority_score"] = result["severity"].map(SEVERITY_WEIGHT)
    return result.sort_values(
        ["priority_score", "promised_date", "project_id"],
        ascending=[False, True, True],
    ).reset_index(drop=True)


def calculate_metrics(frame: pd.DataFrame, issues: pd.DataFrame) -> dict[str, int]:
    df = normalize_projects(frame)
    active = ~df["status"].isin(TERMINAL_STATUSES)
    issue_codes = issues["issue_code"] if not issues.empty else pd.Series(dtype=str)
    return {
        "Active projects": int(active.sum()),
        "Waiting confirmation": int(df["status"].isin(["WaitingForConfirmation", "QuoteSent"]).sum()),
        "Materials blocked": int((df["status"] == "WaitingForMaterials").sum()),
        "In production": int((df["status"] == "InProduction").sum()),
        "Awaiting review": int(df["status"].isin(["DataAnalysis", "InReview"]).sum()),
        "Delivery risks": int(issue_codes.isin(["DELIVERY_AT_RISK", "DELIVERY_OVERDUE"]).sum()),
        "Critical actions": int((issues["severity"] == "Critical").sum()) if not issues.empty else 0,
    }


def build_daily_brief(issues: pd.DataFrame, limit: int = 5) -> str:
    if issues.empty:
        return "No operational risks require attention today."
    unique = issues.drop_duplicates("project_id").head(limit)
    lines = [f"{issues['project_id'].nunique()} project(s) require attention today."]
    for _, issue in unique.iterrows():
        lines.append(f"{issue['project_id']}: {issue['explanation']} {issue['recommended_action']}")
    return "\n".join(lines)


def build_slack_brief(issues: pd.DataFrame, reference_date: object | None = None, limit: int = 5) -> str:
    """Create a concise, copy-ready Slack update without sending it."""
    date = pd.Timestamp(reference_date or pd.Timestamp.today()).strftime("%d %b %Y")
    if issues.empty:
        return f"*Daily experiment operations brief — {date}*\n:white_check_mark: No rule-based risks require attention."

    severity_counts = issues["severity"].value_counts()
    summary = " · ".join(
        f"{int(severity_counts.get(level, 0))} {level.lower()}"
        for level in ["Critical", "High", "Medium"]
        if severity_counts.get(level, 0)
    )
    lines = [
        f"*Daily experiment operations brief — {date}*",
        f":rotating_light: *{issues['project_id'].nunique()} projects need attention* ({summary})",
        "",
        "*Top actions*",
    ]
    for _, issue in issues.drop_duplicates("project_id").head(limit).iterrows():
        owner = issue["owner"] or "Unassigned"
        icon = ":red_circle:" if issue["severity"] == "Critical" else ":large_orange_circle:"
        lines.append(
            f"{icon} *{issue['project_id']} — {issue['customer']}* | Owner: {owner}\n"
            f"    {issue['explanation']} _Next:_ {issue['recommended_action']}"
        )
    lines.extend(
        [
            "",
            "*Manager check before stand-up ends*",
            "• Every critical/high item has an owner.",
            "• Every owner confirms a next step and deadline.",
            "• Supplier, customer, schedule, or QC escalations are recorded.",
        ]
    )
    return "\n".join(lines)


def onboarding_checklist(row: pd.Series) -> list[dict[str, object]]:
    """Return named onboarding checks with actionable guidance."""
    checks = [
        ("Organization details received", bool(row.get("customer")), "Add the customer organization."),
        ("Internal project owner assigned", bool(row.get("owner")), "Assign one accountable owner."),
        ("Experiment requirements collected", bool(row.get("experiment_type")), "Confirm the experiment type and requirements."),
        (
            "Sequences received and validated",
            bool(row.get("sequence_count")) and row.get("sequence_count", 0) > 0,
            "Add a positive sequence count after validation.",
        ),
        (
            "Target selected when required",
            bool(row.get("target")) or row.get("experiment_type") in {"expression", "thermostability"},
            "Select the required target antigen.",
        ),
        ("Feasibility review completed", row.get("status") != "Draft", "Complete feasibility review."),
        (
            "Quote issued or confirmed",
            row.get("quote_status") in {"Sent", "Confirmed", "Not required"},
            "Issue the quote or record confirmation.",
        ),
        ("Expected timeline communicated", pd.notna(row.get("promised_date")), "Record the promised delivery date."),
        (
            "Invoice information collected",
            row.get("invoice_status") not in {"", "Missing"},
            "Collect and record invoice information.",
        ),
        (
            "Customer notified of project status",
            pd.notna(row.get("last_customer_update")),
            "Send and log the first customer update.",
        ),
    ]
    return [
        {"step": step, "complete": bool(complete), "action": "" if complete else action}
        for step, complete, action in checks
    ]


def onboarding_progress(row: pd.Series) -> tuple[int, int]:
    """Infer a transparent customer-onboarding checklist from project fields."""
    checks = onboarding_checklist(row)
    return sum(item["complete"] for item in checks), len(checks)
