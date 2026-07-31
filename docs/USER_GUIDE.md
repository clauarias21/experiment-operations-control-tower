# User guide

## 1. Start the application

### Requirements

- Python 3.11 or newer
- Git

Download the project by opening a terminal and running:

```bash
git clone https://github.com/clauarias21/experiment-operations-control-tower.git
cd experiment-operations-control-tower
```

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown in the terminal, normally
`http://localhost:8501`. Keep the terminal open while using the application.
The app uses the included synthetic dataset until you upload another CSV.

If the browser does not open automatically, copy the local URL from the
terminal into any modern browser.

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

Return to the terminal window running Streamlit and press `Control+C`.

## 11. Troubleshooting

### `python` or `py` is not recognized

Install Python 3.11 or newer from [python.org](https://www.python.org/downloads/)
and reopen the terminal.

### The local page cannot be reached

Confirm that the Streamlit command is still running. Closing the terminal stops
the local server. Restart the application using the command for your operating
system above.

### Port 8501 is already in use

Choose another port:

```bash
python -m streamlit run app.py --server.port 8502
```

Then open `http://localhost:8502`.

### Package installation fails

Confirm that the virtual environment is active, then upgrade the installer and
retry:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```
