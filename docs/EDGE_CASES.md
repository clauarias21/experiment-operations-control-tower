# Edge-case catalogue

| Scenario | Current behavior | Human response |
|---|---|---|
| Empty CSV | Stops and offers a header template | Add at least one project |
| Malformed CSV encoding or delimiter | Stops with a plain-language recovery message | Export UTF-8 comma-separated CSV |
| Missing required column | Lists missing columns and offers template | Add columns without renaming existing fields |
| Duplicate project ID | Stops because issues cannot be attributed reliably | Correct identifiers at the source |
| Unknown status or experiment type | Stops to prevent misleading lifecycle metrics | Map to a documented accepted value |
| Invalid required date | Stops before risk calculations | Correct the date to `YYYY-MM-DD` |
| No records match filters | Shows an empty-state explanation | Clear or adjust filters |
| Optional target is blank | Accepted for expression and thermostability | No action unless the experiment requires a target |
| Required target not ordered | High operational risk | Order or confirm the target |
| Material ETA after lab slot | High or critical schedule conflict | Expedite, substitute, or reschedule |
| Project in one stage too long | Stalled-status risk | Identify blocker and assign dated next step |
| Promised date is near or passed | High or critical delivery risk | Review recovery plan and customer communication |
| Owner is missing | High accountability risk | Assign a project owner |
| Customer update never recorded | Missing-update risk | Send and log an update |
| Customer update older than seven days | Stale-update risk | Send current status |
| High-priority supplier block | Critical risk | Escalate and identify fallback |
| `Done` without approved QC | Critical contradiction | Hold delivery and complete QC review |
| `InReview` without reviewer | High handoff risk | Assign a reviewer |
| Next action is missing | High coordination risk | Add a concrete action and due date |
| Multiple issues on one project | Shows separate issue rows; brief mentions project once | Review all causes before acting |
| Source dates age over time | Alerts change with current reference date | Use the displayed reference date when interpreting demo results |
| Real confidential data | Technically loadable but explicitly discouraged | Use only synthetic or safely anonymized data |

## Not yet implemented

- Circular or multi-project dependency graphs
- Time-zone-aware timestamps
- Project-specific service-level thresholds
- User accounts, permissions, or audit history
- Persistent acknowledgement or assignment of alerts
- Live supplier, finance, email, calendar, or laboratory integrations
- Formal compliance, quality-management, or electronic-signature controls

These limitations should remain explicit in the README and portfolio discussion.

