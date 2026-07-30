# Experiment Operations Control Tower

A portfolio prototype that turns customer, experiment, supplier, and delivery data into a prioritized daily operating view for an automated biology lab.

> **Disclaimer:** This is an independent demonstration built with synthetic data. It is inspired by publicly documented automated-lab workflows and is not affiliated with, endorsed by, or connected to Adaptyv Bio. It never calls a live Adaptyv API.

## Why this project

Automated experiments still create operational handoffs: customer confirmation, quote and invoice administration, material readiness, lab scheduling, data QC, review, and delivery. The control tower applies transparent Python rules to identify where projects need attention before those handoffs become delays.

## Features

- End-to-end lifecycle from `Draft` through `Done`
- KPI dashboard and lifecycle filters
- Deterministic detection of 12+ commercial, material, scheduling, communication, and QC risks
- Ranked action queue and downloadable daily brief
- Customer-onboarding progress view
- Supplier and material-readiness view
- Cleaned-project and issue-report CSV exports
- Local mock API-shaped data layer
- Synthetic biotechnology project data
- Automated tests with no API key or paid service

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then open the local address printed in Terminal, normally
`http://localhost:8501`. Keep Terminal open while using the app and press
`Control+C` when you want to stop it.

Run tests:

```bash
pytest -q
```

## Project structure

```text
app.py                       Streamlit interface
control_tower/operations.py  Validation, risk rules, metrics, reporting
control_tower/mock_api.py    Local API-shaped accessors
data/demo_projects.csv       Synthetic demo dataset
tests/test_operations.py     Deterministic business-logic tests
docs/USER_GUIDE.md           How to use every screen
docs/DATA_DICTIONARY.md      Accepted CSV fields and values
docs/GITHUB_PUBLISHING.md    Safe publishing walkthrough
```

## Risk rules

The engine flags unconfirmed quotes, invoice follow-up, unordered targets, material ETA after lab slots, stalled statuses, delivery risk, missing ownership, stale customer communication, high-priority supplier blocks, completion without QC, missing reviewers, and undefined next actions. Each result includes severity, explanation, and a recommended action.

## Data assumptions

- Dates use ISO `YYYY-MM-DD`.
- `target` may be blank for expression and thermostability experiments.
- Stalled-status thresholds are portfolio assumptions, not service-level commitments.
- Delivery risk is a simple rule based on promised date and lifecycle position.
- Onboarding progress is inferred from existing fields and is not a compliance workflow.

## Mock integration

`control_tower/mock_api.py` provides local equivalents for:

```text
GET /experiments
GET /experiments/{project_id}
GET /suppliers
GET /operations/risks
```

These are illustrative local interfaces, not deployed endpoints.

## Screenshots

Add final screenshots here after running the app:

- Control-tower overview
- Prioritized action queue
- Customer onboarding
- Supplier and materials view

## Manual verification checklist

- Upload the demo CSV and a malformed CSV.
- Confirm filters update metrics and tables.
- Check the ranked issues against the source records.
- Download all three exports.
- Verify the mock API preview contains synthetic data only.

## Documentation

- [User guide](docs/USER_GUIDE.md)
- [CSV data dictionary](docs/DATA_DICTIONARY.md)
- [GitHub publishing guide](docs/GITHUB_PUBLISHING.md)
- [UX/UI research and journey](docs/UX_RESEARCH.md)
- [Edge-case catalogue](docs/EDGE_CASES.md)

## Privacy

Only synthetic demonstration data belongs in this repository. Never commit
customer records, unpublished protein sequences, supplier contracts, invoices,
API tokens, passwords, or `.env` files.
