"""Generic audit trail helper.

WK Payroll relies on Frappe's built-in Version doctype (enabled via
`track_changes: 1` in each doctype JSON) for field-level history, and on
the standard Comment/Timeline for user-facing activity. This module adds
a narrow, additional audit record for the handful of doctypes where the
business requires an explicit Old Value / New Value / Reason trail
(Employee Deduction balances, Manual Adjustments, GOSI profile changes)
that goes beyond what automatic versioning captures.

Kept intentionally lightweight for Phase 1: only doctypes that opt in via
`AUDITED_DOCTYPES` are processed, so this global on_change hook is cheap
for every other document in the system.
"""

from __future__ import annotations

import frappe

# Doctypes that should get an explicit "WK Payroll Audit Log" entry
# whenever a tracked field changes, in addition to standard Version
# history. Populated as later modules (Loans, Deductions, GOSI,
# Manual Adjustments) are built.
AUDITED_DOCTYPES = {
	"Payroll Settings": ["payroll_days_default", "round_method"],
	"Salary Component": ["default_value", "formula", "status"],
}


def log_change(doc, method=None):
	"""Called on `on_change` for every doctype in the system (see hooks.py).
	Cheaply no-ops unless the doctype is one we explicitly audit.
	"""
	fields = AUDITED_DOCTYPES.get(doc.doctype)
	if not fields:
		return

	if not doc.get("_doc_before_save"):
		# Nothing to diff against (e.g. brand new document)
		return

	before = doc.get_doc_before_save()
	if not before:
		return

	for fieldname in fields:
		old_value = before.get(fieldname)
		new_value = doc.get(fieldname)
		if old_value == new_value:
			continue

		if not frappe.db.exists("DocType", "WK Payroll Audit Log"):
			# Audit Log doctype ships in a later Phase 2 module; skip
			# silently until it exists so Phase 1 doesn't hard-fail.
			return

		frappe.get_doc(
			{
				"doctype": "WK Payroll Audit Log",
				"reference_doctype": doc.doctype,
				"reference_name": doc.name,
				"fieldname": fieldname,
				"old_value": old_value,
				"new_value": new_value,
				"changed_by": frappe.session.user,
			}
		).insert(ignore_permissions=True)
