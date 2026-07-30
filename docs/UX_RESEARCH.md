# UX/UI research and product rationale

## Product question

How can an operations generalist understand the health of an automated-lab
portfolio, identify the next action, and investigate the underlying context
without reading every project record?

## Primary users

### Operations generalist

Needs a daily triage view across customers, suppliers, finance, lab scheduling,
and internal ownership. Success means identifying urgent work in minutes.

### Customer onboarding owner

Needs to know whether the experiment is sufficiently defined, commercially
approved, assigned, and communicated before execution begins.

### Lab or materials coordinator

Needs to compare material readiness and expected arrival with reserved lab slots.

### Founder or operations lead

Needs workload and risk visibility without losing the ability to inspect the
source record behind an alert.

## Journey

| Stage | User question | Interface response |
|---|---|---|
| Load | Is this the right file? | Demo fallback, upload prompt, schema validation |
| Orient | What needs attention? | KPIs, lifecycle summary, daily brief |
| Prioritize | What should happen first? | Severity-ranked action table |
| Diagnose | Why was this flagged? | Explanation, recommended action, source register |
| Coordinate | Who or what is blocking it? | Onboarding and supplier views |
| Act | What should I take away? | Cleaned data, issue report, daily brief exports |
| Audit | Can I explain the logic? | Guide, rule categories, tests, assumptions |

## Design principles

1. **Urgency before detail.** The control tower opens on workload and action,
   not the full register.
2. **Progressive disclosure.** Explanations, detailed records, mock integration,
   and edge cases are available without overwhelming the first screen.
3. **Transparent automation.** Alerts show the rule outcome, explanation, and
   recommended human action.
4. **Error recovery.** Blocking errors explain what happened, how to fix it, and
   preserve the user's source file.
5. **Human accountability.** The tool recommends; an owner decides before any
   customer, supplier, financial, schedule, or QC action.
6. **Theme resilience.** KPI surfaces use inherited text colors and translucent
   backgrounds so light and dark themes remain readable.
7. **Semantic color grouping.** Lifecycle statuses share colors when they belong
   to the same operational phase. Text labels and markers remain present so
   color is never the only carrier of meaning.

## Lifecycle color system

| Operational phase | Statuses | Color |
|---|---|---|
| Setup and approval | Draft, WaitingForConfirmation, QuoteSent | Blue |
| Materials and queue | WaitingForMaterials, InQueue | Amber |
| Lab execution | InProduction | Purple |
| Analysis and review | DataAnalysis, InReview | Teal |
| Delivered | Done | Green |
| Canceled | Canceled | Gray |

Grouping communicates the user journey more clearly than assigning ten unrelated
colors, while individual status labels preserve the precise lifecycle state.

## Research basis

- Streamlit recommends persistent controls in the sidebar and tabs/expanders to
  organize secondary detail.
- GOV.UK validation guidance recommends explaining both what went wrong and how
  to fix it, using specific plain-language errors.
- Established dashboard practice favors surfacing errors, warnings, and healthy
  state first, then revealing detailed metrics progressively.

## Usability test script

Ask a test participant to:

1. Explain the project lifecycle in their own words.
2. Identify the three most urgent projects.
3. Explain why one supplier-blocked project is at risk.
4. Find a project with missing ownership.
5. Determine whether a project can be delivered when QC is incomplete.
6. Upload a malformed CSV and explain how they would fix it.
7. Apply filters that return no projects and recover.
8. Download the daily brief.

Measure task completion, errors, time to first correct priority, and whether the
participant can explain why an alert exists.

## Future research

- Test with three to five operations or laboratory users.
- Confirm stalled-status thresholds against actual service expectations.
- Determine whether project-level acknowledgements and assigned follow-up dates
  are needed.
- Test the dashboard at larger volumes and with keyboard-only navigation.
- Validate terminology with both commercial and laboratory users.
