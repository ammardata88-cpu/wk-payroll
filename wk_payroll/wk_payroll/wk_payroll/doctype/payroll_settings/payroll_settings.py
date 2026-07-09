# Copyright (c) 2026, WK Payroll and contributors
# For license information, please see license.txt

from __future__ import annotations

import frappe
from frappe import _
from frappe.model.document import Document


class PayrollSettings(Document):
	"""Single doctype holding global Payroll configuration
	(Module 11 - Payroll Settings).

	The single most important value here is `payroll_days_default`,
	which implements the core Payroll Philosophy of this app: salary
	is always calculated on a fixed 30-day month, never on the actual
	number of calendar days. See docs/payroll_philosophy.md.
	"""

	def validate(self):
		self.validate_payroll_days()
		self.validate_priorities()
		self.validate_unique_default_company_accounts()

	def validate_payroll_days(self):
		if not self.payroll_days_default:
			self.payroll_days_default = 30

		if self.payroll_days_default < 28 or self.payroll_days_default > 31:
			frappe.msgprint(
				_(
					"Payroll Days is set to {0}. The Payroll Philosophy for this "
					"app assumes 30 fixed days; using an unusual value will affect "
					"every Daily Salary and deduction calculation across all "
					"companies."
				).format(self.payroll_days_default),
				indicator="orange",
				alert=True,
			)

	def validate_priorities(self):
		if self.loan_priority == self.deduction_priority:
			frappe.throw(
				_("Loan Priority and Deduction Priority must be different values.")
			)

	def validate_unique_default_company_accounts(self):
		seen = set()
		for row in self.payroll_accounts:
			if row.company in seen:
				frappe.throw(
					_("Row #{0}: Payroll Accounts for company {1} are defined more than once.").format(
						row.idx, frappe.bold(row.company)
					)
				)
			seen.add(row.company)


@frappe.whitelist()
def get_payroll_days(company: str | None = None) -> int:
	"""Central helper every other WK Payroll module should call instead
	of hardcoding 30, so a future per-company override only needs to be
	added here once.
	"""
	settings = frappe.get_cached_doc("Payroll Settings")
	return settings.payroll_days_default or 30


@frappe.whitelist()
def get_company_accounts(company: str) -> dict:
	"""Return the WK Payroll Account row configured for `company`, used
	by the Payroll Wizard's Journal Entry posting step."""
	settings = frappe.get_cached_doc("Payroll Settings")
	for row in settings.payroll_accounts:
		if row.company == company:
			return row.as_dict()

	frappe.throw(
		_("No Payroll Accounts are configured for company {0} in Payroll Settings.").format(
			frappe.bold(company)
		)
	)
