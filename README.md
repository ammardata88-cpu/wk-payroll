# WK Payroll

A modern, wizard-based Payroll Management System for **ERPNext v15**, built as a
standalone Frappe app. WK Payroll does not modify any ERPNext core files and is
installed like any other bench app.

> **Status: Phase 1 of a multi-phase build.** This app is a large system (26
> functional modules per the original specification). Rather than generate
> everything shallowly in one pass, it is being built in reviewable phases.
> See [Roadmap](#roadmap) below for what exists today vs. what's next.

## Payroll Philosophy

Salary is always calculated on a **fixed 30-day payroll month**, regardless of
the actual number of calendar days (28/29/30/31) in that month.

```
Daily Salary = Basic Salary / 30
```

Example: Basic Salary 6,000 SAR → Daily Salary 200 SAR. 2 days absent → 400 SAR
deduction, in every month of the year, including February and 31-day months.

This is configurable in **Payroll Settings → Payroll Days (Default)**, but the
shipped default is always `30`.

## Installation

```bash
bench get-app wk_payroll <repo-url>
bench --site your-site.local install-app wk_payroll
bench --site your-site.local migrate
```

**Requires:** `frappe`, `erpnext`, and `hrms` apps already installed on the site
(checked automatically in `before_install`).

## What's included today (Phase 1)

| Module (spec #) | Doctype(s) | Notes |
|---|---|---|
| 11. Payroll Settings | `Payroll Settings` (Single) | `payroll_days_default` (default 30), round method, attendance source, loan/deduction priority, accounting method, per-company `WK Payroll Account` and `WK Payroll Bank Account` child tables |
| 2. Salary Components | `Salary Component` | Allowance/Deduction, taxable/GOSI/EOS flags, flat value or sandboxed formula (`base`, `gross`, `days_in_month`), priority ordering |

Both doctypes ship with:
- Full DocType JSON + Python controller + client script
- Field-level `track_changes` (Versioning/Timeline support out of the box)
- Role-based permissions (Payroll Manager, Payroll Officer, HR Officer, System Manager)
- Unit tests (`test_payroll_settings.py`, `test_salary_component.py`)
- App-level scaffolding: `hooks.py` (doc_events, scheduler_events, permission
  query conditions, fixtures), `install.py` (role creation, safe re-runnable
  migration), a starter Workspace, and Phase-2-ready stub utility modules
  (`utils/attendance.py`, `utils/notifications.py`, `utils/permissions.py`,
  `utils/audit.py`) so the scheduler and doc hooks run cleanly before later
  modules land.

## Roadmap

**Phase 2** — Salary Template, Employee Salary Card, GOSI Profiles
**Phase 3** — Attendance Processor, Overtime, Employee Loans, Employee Deductions, Employee Advances
**Phase 4** — Payroll Wizard, Payroll Review Screen, Manual Adjustments, Workflow
**Phase 5** — Accounting Integration (Journal Entry), Bank Export
**Phase 6** — Dashboard, Reports (16 report types), Notifications
**Phase 7** — Print Formats, full Arabic/RTL translation pass, fixtures/sample data, API docs

## Project layout

```
wk_payroll/
├── README.md
├── LICENSE
├── setup.py
├── pyproject.toml
├── requirements.txt
└── wk_payroll/                # app package
    ├── hooks.py
    ├── install.py
    └── wk_payroll/            # "WK Payroll" module (modules.txt)
        ├── doctype/
        │   ├── payroll_settings/
        │   ├── salary_component/
        │   ├── wk_payroll_account/       (child table)
        │   └── wk_payroll_bank_account/  (child table)
        ├── workspace/wk_payroll/
        ├── report/  page/  dashboard/  print_format/   (Phase 2+)
    ├── utils/
    │   ├── attendance.py      (Phase 2 stub, wired in hooks.py)
    │   ├── notifications.py   (Phase 2 stub, wired in hooks.py)
    │   ├── permissions.py     (Phase 2 stub, wired in hooks.py)
    │   └── audit.py           (active - generic on_change hook)
    ├── public/{css,js}
    ├── templates/  api/  patches/  fixtures/  translations/
```

## Running tests

```bash
bench --site your-site.local run-tests --app wk_payroll
```
