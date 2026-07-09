# Copyright (c) 2026, WK Payroll and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class WKPayrollAccount(Document):
	"""Per-company GL account mapping used by the Payroll Wizard's
	Journal Entry posting step (Module 16 - Accounting Integration)."""

	pass
