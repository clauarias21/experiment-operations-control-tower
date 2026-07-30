# CSV data dictionary

Use one row per customer project. Column names are case-sensitive.

| Field | Meaning | Example |
|---|---|---|
| `project_id` | Unique project identifier | `PRJ-014` |
| `customer` | Synthetic customer or organization | `HelixForge` |
| `experiment_type` | `screening`, `affinity`, `expression`, or `thermostability` | `screening` |
| `target` | Target antigen; may be blank when not required | `EGFR` |
| `sequence_count` | Positive number of protein sequences | `96` |
| `status` | Lifecycle status listed below | `WaitingForMaterials` |
| `owner` | Accountable internal owner | `Claudia` |
| `submission_date` | Project submission date | `2026-07-08` |
| `promised_date` | Expected result-delivery date | `2026-08-03` |
| `quote_status` | Commercial approval state | `Confirmed` |
| `invoice_status` | Finance administration state | `Paid` |
| `target_supplier` | Material supplier | `BioTarget AG` |
| `target_order_status` | Order readiness state | `Delayed` |
| `target_eta` | Expected material arrival | `2026-08-04` |
| `reagents_ready` | `Yes` or `No` | `No` |
| `lab_slot` | Scheduled laboratory start | `2026-08-01` |
| `data_qc_status` | QC state | `Pending` |
| `last_customer_update` | Most recent logged update | `2026-07-18` |
| `priority` | `Low`, `Medium`, `High`, or `Critical` | `High` |
| `notes` | Short operational context | `Target antigen delayed` |
| `status_since` | Date the current status began | `2026-07-14` |
| `reviewer` | Final data reviewer | `Lea` |
| `next_action` | Concrete operational next step | `Escalate supplier` |

## Lifecycle statuses

```text
Draft
WaitingForConfirmation
QuoteSent
WaitingForMaterials
InQueue
InProduction
DataAnalysis
InReview
Done
Canceled
```

## Date format

Use `YYYY-MM-DD`. Empty optional dates are permitted, but
`submission_date`, `promised_date`, and `status_since` must be valid.

## Validation

The application rejects duplicate or blank project IDs, unsupported statuses,
unsupported experiment types, invalid required dates, and non-positive sequence
counts. Operational inconsistencies are shown as risks instead of blocking the
dashboard.

