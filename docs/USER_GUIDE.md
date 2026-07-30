# User guide

## 1. Start the application

Open Terminal and run:

```bash
cd "/Users/claudiaariascoquil/Documents/Codex/2026-07-29/referenced-chatgpt-conversation-this-is-untrusted/adaptyv-lab-logistics-control-tower"
source .venv/bin/activate
streamlit run app.py
```

Open the local URL shown in Terminal. The app uses the included synthetic
dataset until you upload another CSV.

## 2. Control tower

The KPI cards summarize the currently filtered projects:

- **Active projects:** everything except `Done` and `Canceled`.
- **Waiting confirmation:** feasibility or quote approval handoffs.
- **Materials blocked:** projects in `WaitingForMaterials`.
- **In production:** assays currently being executed.
- **Awaiting review:** projects in data analysis or final review.
- **Delivery risks:** projects detected as late or close to their promised date.
- **Critical actions:** individual issues carrying critical severity.

The daily brief turns the highest-ranked issues into a concise handoff. The
action table explains each rule and recommends a next step.

Select **Prepare Slack update** to generate a copy-ready stand-up message. The
application does not send it automatically. Review the wording and copy it into
the appropriate internal channel, or download it as a text file.

Managers should close each review with four decisions:

1. Who owns the issue?
2. What is the next action and deadline?
3. Does a supplier, customer, schedule, finance, or QC blocker need escalation?
4. When will the issue be reviewed again?

## 3. Filters

Open the left sidebar to filter by status, owner, priority, or supplier. Every
dashboard table and KPI updates to match the filtered project set.

## 4. Customer onboarding

This tab infers completion of ten onboarding steps from the uploaded fields.
It is a portfolio demonstration, not a regulatory or compliance checklist.
Use it to find missing owners, requirements, quotes, timelines, invoice
information, or customer updates.

Choose a project below the portfolio table to see every onboarding step,
completion state, and recommended action. The first incomplete action is
highlighted to make the handoff easier.

## 5. Suppliers and materials

This view compares each target delivery date with its scheduled laboratory
slot. `ETA after lab slot` means the current schedule cannot work without an
expedite, alternate material source, or rescheduled slot.

## 6. Project register

The register exposes the normalized source records. Dates and sequence counts
are parsed before display. It is useful for checking whether an alert matches
the underlying data.

## 7. Mock API

This tab previews a local JSON representation and example route names. It does
not create a server endpoint and never contacts Adaptyv or another external
service.

## 8. Uploading your own CSV

Use the upload control in the sidebar. The app checks the schema and stops with
an actionable error if required columns, dates, statuses, experiment types, or
project identifiers are invalid. See [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

Use synthetic or anonymized data only.

## 9. Downloads

The control-tower tab provides:

- normalized project records;
- the detailed issue report;
- the daily operations brief.

Downloads remain on your computer and are not uploaded by the application.

## 10. Stop the application

Return to the Terminal window running Streamlit and press `Control+C`.
