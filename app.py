"""Streamlit interface for the Experiment Operations Control Tower."""

from __future__ import annotations

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from control_tower.operations import (
    ALLOWED_STATUSES,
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

ROOT = Path(__file__).parent
DEMO_DATA = ROOT / "data" / "demo_projects.csv"
TODAY = pd.Timestamp.today().normalize()
STATUS_GROUPS = {
    "Draft": ("Setup & approval", "#4C78A8", "🔵"),
    "WaitingForConfirmation": ("Setup & approval", "#4C78A8", "🔵"),
    "QuoteSent": ("Setup & approval", "#4C78A8", "🔵"),
    "WaitingForMaterials": ("Materials & queue", "#E6A23C", "🟠"),
    "InQueue": ("Materials & queue", "#E6A23C", "🟠"),
    "InProduction": ("Lab execution", "#8E63CE", "🟣"),
    "DataAnalysis": ("Analysis & review", "#25A7A1", "🟦"),
    "InReview": ("Analysis & review", "#25A7A1", "🟦"),
    "Done": ("Delivered", "#34A853", "🟢"),
    "Canceled": ("Canceled", "#7A838A", "⚪"),
}


def display_status(status: str) -> str:
    group, _, marker = STATUS_GROUPS.get(status, ("Unknown", "#7A838A", "⚪"))
    return f"{marker} {status} · {group}"


def render_operations_brief(issue_frame: pd.DataFrame, limit: int = 5) -> None:
    """Render a scannable manager brief with native Streamlit components."""
    if issue_frame.empty:
        with st.container(border=True):
            st.caption(f"DAILY OPERATIONS BRIEF · {TODAY.strftime('%d %b %Y')}")
            st.success("No projects require attention")
            st.write("No rule-based operational risks were detected in the current view.")
        return

    project_count = issue_frame["project_id"].nunique()
    critical_count = int((issue_frame["severity"] == "Critical").sum())
    high_count = int((issue_frame["severity"] == "High").sum())
    with st.container(border=True):
        st.caption(f"DAILY OPERATIONS BRIEF · {TODAY.strftime('%d %b %Y')}")
        title_col, critical_col, high_col = st.columns([3, 1, 1])
        title_col.subheader(f"{project_count} project(s) need attention")
        critical_col.metric("Critical", critical_count)
        high_col.metric("High", high_count)
        st.caption("Review these items first in today’s operations stand-up.")

        severity_icons = {
            "Critical": "🔴",
            "High": "🟠",
            "Medium": "🔵",
            "Low": "⚪",
        }
        top_projects = issue_frame.drop_duplicates("project_id").head(limit)
        for _, issue in top_projects.iterrows():
            severity = str(issue["severity"])
            owner = str(issue["owner"] or "Unassigned")
            st.divider()
            heading_col, owner_col = st.columns([3, 1])
            heading_col.markdown(
                f"**{severity_icons.get(severity, '⚪')} {severity} · "
                f"{issue['project_id']} · {issue['customer']}**"
            )
            owner_col.caption(f"Owner: {owner}")
            st.write(str(issue["explanation"]))
            st.markdown(f"**Next action:** {issue['recommended_action']}")

        remaining = max(project_count - len(top_projects), 0)
        if remaining:
            st.caption(f"+ {remaining} additional project(s) in the prioritized action table below.")

st.set_page_config(page_title="Experiment Operations Control Tower", page_icon="🧬", layout="wide")
st.markdown(
    """
    <style>
    .block-container {max-width: 1450px; padding-top: 1.6rem;}
    [data-testid="stMetric"] {
      background:rgba(20,90,80,.16);
      border:1px solid rgba(91,180,160,.35);
      padding:14px;
      border-radius:12px;
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricValue"] {
      color:inherit;
    }
    .hero {padding:1.25rem 1.4rem;border-radius:16px;background:linear-gradient(120deg,#082f2b,#145a50);color:white;margin-bottom:1rem}
    .hero h1 {margin:0;font-size:2rem}
    .hero p {margin:.4rem 0 0;color:#d9f3ec}
    .disclaimer {font-size:.82rem;color:#50615d}
    .journey {display:flex;flex-wrap:wrap;gap:.45rem;align-items:center;margin:.5rem 0 1rem}
    .stage {padding:.34rem .62rem;border-radius:999px;color:white;font-size:.82rem;font-weight:650}
    .arrow {opacity:.55}
    </style>
    <div class="hero">
      <h1>Experiment Operations Control Tower</h1>
      <p>From customer submission to validated results—one prioritized operational view.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="disclaimer">Independent portfolio prototype using synthetic data. '
    "Inspired by public automated-lab workflows; not affiliated with or integrated into Adaptyv Bio.</p>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Data")
    uploaded = st.file_uploader("Upload project CSV", type=["csv"])
    st.caption("Use the included demo data or upload a file following the documented schema.")

try:
    raw = pd.read_csv(uploaded if uploaded is not None else DEMO_DATA)
except pd.errors.EmptyDataError:
    st.error("The uploaded CSV is empty. Add a header row and at least one project, then upload it again.")
    st.download_button(
        "Download an empty CSV template",
        ",".join(REQUIRED_COLUMNS) + "\n",
        "project_upload_template.csv",
        "text/csv",
    )
    st.stop()
except Exception as exc:
    st.error("The CSV could not be read. Export it as a standard comma-separated UTF-8 file and upload it again.")
    with st.expander("Technical detail"):
        st.code(str(exc))
    st.stop()

validation_errors = validate_projects(raw)
if validation_errors:
    st.error("There is a problem with the uploaded data. Fix the items below and upload the CSV again.")
    for message in validation_errors:
        st.write(f"• {message}")
    st.download_button(
        "Download an empty CSV template",
        ",".join(REQUIRED_COLUMNS) + "\n",
        "project_upload_template.csv",
        "text/csv",
    )
    st.caption("Your uploaded file has not been changed or saved by the application.")
    st.stop()

projects = normalize_projects(raw)
issues = detect_risks(projects, TODAY)

with st.sidebar:
    st.header("Filters")
    status_filter = st.multiselect("Status", ALLOWED_STATUSES)
    owner_options = sorted(value for value in projects["owner"].unique() if value)
    owner_filter = st.multiselect("Owner", owner_options)
    priority_filter = st.multiselect("Priority", sorted(projects["priority"].unique()))
    supplier_options = sorted(value for value in projects["target_supplier"].unique() if value)
    supplier_filter = st.multiselect("Supplier", supplier_options)

mask = pd.Series(True, index=projects.index)
if status_filter:
    mask &= projects["status"].isin(status_filter)
if owner_filter:
    mask &= projects["owner"].isin(owner_filter)
if priority_filter:
    mask &= projects["priority"].isin(priority_filter)
if supplier_filter:
    mask &= projects["target_supplier"].isin(supplier_filter)
filtered = projects[mask]
filtered_issues = issues[issues["project_id"].isin(filtered["project_id"])]

with st.expander("Start here — how this platform works"):
    st.markdown(
        """
        **1. Load** synthetic demo data or upload a correctly structured CSV.  
        **2. Validate** the file structure before any operational calculations run.  
        **3. Detect** commercial, customer, material, scheduling, ownership, delivery, and QC risks using transparent rules.  
        **4. Prioritize** the highest-severity actions and the projects closest to their promised dates.  
        **5. Investigate** onboarding, supplier, project, and mock-API views for context.  
        **6. Export** cleaned records, the issue report, or the daily operations brief for follow-up.

        The application never edits the source CSV. Every alert is advisory and should be reviewed by an operations owner.
        """
    )

st.markdown("**Project journey**")
st.markdown(
    """
    <div class="journey">
      <span class="stage" style="background:#4C78A8">Setup & approval</span>
      <span class="arrow">→</span>
      <span class="stage" style="background:#E6A23C">Materials & queue</span>
      <span class="arrow">→</span>
      <span class="stage" style="background:#8E63CE">Lab execution</span>
      <span class="arrow">→</span>
      <span class="stage" style="background:#25A7A1">Analysis & review</span>
      <span class="arrow">→</span>
      <span class="stage" style="background:#34A853">Delivered</span>
    </div>
    """,
    unsafe_allow_html=True,
)

tabs = st.tabs(
    [
        "Control tower",
        "Customer onboarding",
        "Suppliers & materials",
        "Project register",
        "Mock API",
        "Guide & rules",
    ]
)

with tabs[0]:
    st.caption(
        "Use this screen for the daily operations meeting: scan overall workload, read the brief, "
        "then work down the prioritized action list."
    )
    if filtered.empty:
        st.warning("No projects match the current filters. Clear one or more sidebar filters to restore results.")
    metrics = calculate_metrics(filtered, filtered_issues)
    metric_columns = st.columns(7)
    for column, (label, value) in zip(metric_columns, metrics.items()):
        column.metric(label, value)

    brief_project_count = filtered_issues["project_id"].nunique() if not filtered_issues.empty else 0
    brief_label = (
        f"Daily operations brief · {brief_project_count} project(s) need attention"
        if brief_project_count
        else "Daily operations brief · No projects need attention"
    )
    with st.expander(brief_label, expanded=False):
        render_operations_brief(filtered_issues)
        st.caption(
            "Manager workflow: confirm the risk → assign an owner → agree the next action and deadline → "
            "escalate or communicate → review again at the next stand-up."
        )
        brief_action, brief_download = st.columns([1, 1])
        if brief_action.button("Prepare Slack update", icon="💬", width="stretch"):
            st.session_state["show_slack_brief"] = True
        brief_download.download_button(
            "Download daily brief",
            build_daily_brief(filtered_issues),
            "daily_operations_brief.txt",
            "text/plain",
            width="stretch",
        )
        if st.session_state.get("show_slack_brief", False):
            slack_message = build_slack_brief(filtered_issues, TODAY)
            st.markdown("**Copy-ready Slack message**")
            st.caption("Preview only—nothing has been sent to Slack.")
            st.code(slack_message, language="text")
            st.download_button(
                "Download Slack message",
                slack_message,
                "slack_operations_update.txt",
                "text/plain",
            )
            if st.button("Hide Slack preview"):
                st.session_state["show_slack_brief"] = False
                st.rerun()

    left, right = st.columns([1.45, 1])
    with left:
        st.subheader("Prioritized actions")
        if filtered_issues.empty:
            if filtered.empty:
                st.info("There are no projects to evaluate in the current filtered view.")
            else:
                st.success("No rule-based operational issues were detected in the current view.")
        else:
            st.dataframe(
                filtered_issues[
                    ["severity", "project_id", "customer", "issue_code", "explanation", "recommended_action", "owner"]
                ],
                hide_index=True,
                width="stretch",
            )
    with right:
        st.subheader("Lifecycle distribution")
        status_counts = (
            filtered["status"]
            .value_counts()
            .reindex(ALLOWED_STATUSES, fill_value=0)
            .rename_axis("status")
            .reset_index(name="projects")
        )
        status_counts["group"] = status_counts["status"].map(lambda value: STATUS_GROUPS[value][0])
        lifecycle_chart = (
            alt.Chart(status_counts)
            .mark_bar(cornerRadiusEnd=5)
            .encode(
                x=alt.X("projects:Q", title="Projects", axis=alt.Axis(tickMinStep=1)),
                y=alt.Y("status:N", title=None, sort=ALLOWED_STATUSES),
                color=alt.Color(
                    "group:N",
                    scale=alt.Scale(
                        domain=[
                            "Setup & approval",
                            "Materials & queue",
                            "Lab execution",
                            "Analysis & review",
                            "Delivered",
                            "Canceled",
                        ],
                        range=["#4C78A8", "#E6A23C", "#8E63CE", "#25A7A1", "#34A853", "#7A838A"],
                    ),
                    legend=alt.Legend(title="Operational phase"),
                ),
                tooltip=["status:N", "group:N", "projects:Q"],
            )
            .properties(height=290)
        )
        st.altair_chart(lifecycle_chart, width="stretch")

    st.subheader("Upcoming promised deliveries")
    upcoming = filtered.loc[
        ~filtered["status"].isin(["Done", "Canceled"]),
        ["project_id", "customer", "status", "promised_date", "priority", "owner", "next_action"],
    ].sort_values("promised_date")
    upcoming["status"] = upcoming["status"].map(display_status)
    st.dataframe(upcoming, hide_index=True, width="stretch")

    export_a, export_b, export_c = st.columns(3)
    export_a.download_button(
        "Download cleaned projects",
        projects.to_csv(index=False).encode(),
        "cleaned_projects.csv",
        "text/csv",
    )
    export_b.download_button(
        "Download issue report",
        issues.to_csv(index=False).encode(),
        "operations_issues.csv",
        "text/csv",
    )
    export_c.download_button(
        "Download Slack update",
        build_slack_brief(issues, TODAY),
        "slack_operations_update.txt",
        "text/plain",
    )

with tabs[1]:
    st.subheader("Customer onboarding")
    st.caption(
        "Use this before accepting a new project into operations. It highlights incomplete handoffs "
        "but does not modify source data or replace a formal onboarding process."
    )
    if filtered.empty:
        st.info("No onboarding records match the current filters.")
    onboarding_rows = []
    for _, row in filtered.iterrows():
        complete, total = onboarding_progress(row)
        onboarding_rows.append(
            {
                "project_id": row["project_id"],
                "customer": row["customer"],
                "owner": row["owner"] or "Unassigned",
                "experiment": row["experiment_type"],
                "completed_steps": f"{complete}/{total}",
                "progress": complete / total,
                "quote": row["quote_status"],
                "invoice": row["invoice_status"],
                "next_action": row["next_action"] or "Missing",
            }
        )
    onboarding = pd.DataFrame(onboarding_rows)
    st.dataframe(
        onboarding,
        hide_index=True,
        width="stretch",
        column_config={"progress": st.column_config.ProgressColumn("Onboarding", min_value=0, max_value=1)},
    )
    if not filtered.empty:
        st.subheader("Project checklist")
        selected_onboarding_project = st.selectbox(
            "Choose a project to inspect",
            filtered["project_id"].tolist(),
            key="onboarding_project",
        )
        selected_row = filtered.loc[filtered["project_id"] == selected_onboarding_project].iloc[0]
        checklist = onboarding_checklist(selected_row)
        completed_steps = sum(item["complete"] for item in checklist)
        st.progress(
            completed_steps / len(checklist),
            text=f"{completed_steps} of {len(checklist)} onboarding steps complete",
        )

        checklist_frame = pd.DataFrame(
            [
                {
                    "Status": "✅ Complete" if item["complete"] else "⚠️ Needs attention",
                    "Onboarding step": item["step"],
                    "Recommended action": item["action"] or "No action needed",
                }
                for item in checklist
            ]
        )
        st.dataframe(
            checklist_frame,
            hide_index=True,
            width="stretch",
            column_config={
                "Status": st.column_config.TextColumn("Status", width="small"),
                "Onboarding step": st.column_config.TextColumn("Onboarding step", width="medium"),
                "Recommended action": st.column_config.TextColumn("Recommended action", width="large"),
            },
        )

        missing_steps = [item["action"] for item in checklist if not item["complete"]]
        if missing_steps:
            st.warning(
                f"{selected_onboarding_project} has {len(missing_steps)} incomplete onboarding step(s). "
                f"First recommended action: {missing_steps[0]}"
            )
        else:
            st.success(f"{selected_onboarding_project} has completed all inferred onboarding steps.")

    with st.expander("How onboarding completion is calculated"):
        st.markdown(
            """
            The checklist reads ten existing project fields. It does not write back to the CSV.
            A step is complete only when the corresponding information is present or the workflow
            has progressed beyond that handoff. Review the detailed checklist before moving a project
            into materials preparation or the laboratory queue.
            """
        )

with tabs[2]:
    st.subheader("Supplier and materials readiness")
    st.caption(
        "Use this before committing or keeping a lab slot. A late material ETA requires an expedite, "
        "alternate source, or rescheduled slot."
    )
    if filtered.empty:
        st.info("No supplier or material records match the current filters.")
    materials = filtered[
        [
            "project_id",
            "customer",
            "target",
            "target_supplier",
            "target_order_status",
            "target_eta",
            "reagents_ready",
            "lab_slot",
            "priority",
            "status",
        ]
    ].copy()
    materials["status"] = materials["status"].map(display_status)
    materials["ETA after lab slot"] = materials["target_eta"] > materials["lab_slot"]
    st.dataframe(materials, hide_index=True, width="stretch")

    supplier = (
        materials[materials["target_supplier"].ne("")]
        .groupby("target_supplier", as_index=False)
        .agg(
            projects=("project_id", "count"),
            delayed=("target_order_status", lambda values: int(values.isin(["Delayed", "Backordered"]).sum())),
            late_to_slot=("ETA after lab slot", "sum"),
        )
        .rename(columns={"target_supplier": "supplier"})
    )
    st.subheader("Supplier risk summary")
    st.dataframe(supplier, hide_index=True, width="stretch")

with tabs[3]:
    st.subheader("Project register")
    st.caption(
        "This is the normalized source-of-truth view used by the rules. Check it whenever an alert "
        "looks surprising."
    )
    register = filtered.copy()
    register["status"] = register["status"].map(display_status)
    st.dataframe(register, hide_index=True, width="stretch")
    st.caption(f"Reference date for risk rules: {TODAY.date()}")

with tabs[4]:
    st.subheader("Mock API preview")
    st.warning("Local demonstration only. No live API calls are made and no external data is transmitted.")
    if filtered.empty:
        st.info("Clear the filters to select a project for the mock API preview.")
    else:
        chosen = st.selectbox("Project", filtered["project_id"].tolist())
        record = filtered.loc[filtered["project_id"] == chosen].iloc[0]
        st.code(
            pd.Series(record).to_json(date_format="iso", indent=2),
            language="json",
        )
    st.code(
        "GET /experiments\nGET /experiments/{project_id}\nGET /suppliers\nGET /operations/risks",
        language="http",
    )

with tabs[5]:
    st.subheader("How decisions are made")
    st.write(
        "The control tower uses deterministic Python rules, not a generative AI model. "
        "That makes every alert repeatable, testable, and explainable."
    )
    st.markdown(
        """
        **Blocking validation errors** stop the dashboard because the calculations would be unreliable:

        - missing required columns;
        - blank or duplicate project IDs;
        - unsupported lifecycle statuses or experiment types;
        - missing required dates;
        - non-positive sequence counts.

        **Operational risks** do not stop the dashboard. They appear as prioritized actions:

        - commercial handoffs such as unconfirmed quotes or overdue invoices;
        - unordered, delayed, or late-arriving materials;
        - stalled lifecycle stages and delivery-date risk;
        - missing owners, reviewers, customer updates, or next actions;
        - projects marked complete without QC approval.
        """
    )
    st.subheader("Severity and human review")
    st.markdown(
        """
        - **Critical:** likely delivery, supplier, or QC failure requiring immediate review.
        - **High:** material blocker, missing accountability, or near-term schedule risk.
        - **Medium:** communication or process hygiene issue that can become a blocker.
        - **Low:** informational issue with limited immediate impact.

        Severity is a prioritization aid. An operations owner should confirm context before contacting
        a customer, changing a lab slot, escalating a supplier, or holding data delivery.
        """
    )
    st.subheader("Lifecycle color legend")
    st.markdown(
        """
        🔵 **Setup & approval** — Draft, WaitingForConfirmation, QuoteSent  
        🟠 **Materials & queue** — WaitingForMaterials, InQueue  
        🟣 **Lab execution** — InProduction  
        🟦 **Analysis & review** — DataAnalysis, InReview  
        🟢 **Delivered** — Done  
        ⚪ **Canceled** — Canceled

        Labels remain visible everywhere because color alone is not sufficient for accessibility.
        """
    )
    st.subheader("Known edge cases")
    st.markdown(
        """
        - **Empty or malformed upload:** the app stops, explains the correction, and offers a template.
        - **No filter results:** the app preserves filters and explains how to restore projects.
        - **Blank optional target:** permitted for expression and thermostability work.
        - **Done without QC:** treated as critical and delivery should be held for review.
        - **Material arrives after lab slot:** treated as a schedule conflict, even if the order itself is not marked delayed.
        - **Missing customer update:** distinguished from a stale recorded update.
        - **Multiple issues on one project:** each issue remains visible, while the daily brief mentions the project once.
        - **Future or stale synthetic dates:** risk results depend on the reference date shown in the project register.
        """
    )
