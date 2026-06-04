# Compliance Policy Tracker

A Streamlit dashboard for tracking, reviewing, and reporting on compliance policies — covering AML/BSA, KYC/CDD, Data Privacy, Operational Risk, Sanctions/OFAC, and more.

## Features

- **Policy Library** — manage policies with category, owner, version, review dates, and regulatory references
- **Overdue Alerts** — automatic flagging of overdue and expiring-soon policies
- **Review Workflow** — record review outcomes, version bumps, and next review dates
- **Review History** — full audit trail per policy
- **Dashboard** — KPI cards, overdue alerts, category/status charts, upcoming review table
- **Excel Export** — color-coded policy register with summary sheet

## Workflow

| Page | Purpose |
|------|---------|
| 1 Dashboard | KPIs, overdue alerts, upcoming review calendar |
| 2 Policies | Browse, add, edit, and delete policies |
| 3 Review | Record review outcomes and update next review dates |
| 4 Export | Download color-coded Excel policy register |

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

12 sample policies are loaded automatically (AML, KYC, GDPR, OFAC, Credit Risk, IT Security...).

## Compliance Status Logic

| Status | Condition |
|--------|-----------|
| Overdue | Past next_review_date and Active |
| Expiring Soon | Within 30 days of next_review_date and Active |
| Current | Active and more than 30 days away |
| Other | Matches the policy's own status (Draft, Archived, Expired) |

## Tech Stack

- Python 3.10+, Streamlit, SQLite, pandas, openpyxl

## Tests

```bash
python -m pytest tests/ -v
```

49 tests across models, database, and analytics.
