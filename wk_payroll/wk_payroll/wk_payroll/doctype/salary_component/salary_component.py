# Copyright (c) 2026, WK Payroll and contributors
# For license information, please see license.txt

from __future__ import annotations

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils.safe_exec import safe_exec

#: Variables a Salary Component formula is allowed to reference.
#: Kept in sync with the description shown on the `formula` field.
ALLOWED_FORMULA_VARS = {"base", "gross", "employee", "days_in_month"}


class SalaryComponent(Document):
	"""Custom component manager (Module 2 - Salary Components).

	A component is either an Allowance or a Deduction and can either
	carry a flat `default_value` or a `formula` that is evaluated per
	employee at payroll time (e.g. transportation = base * 0.10).
	"""

	def validate(self):
		self.validate_formula()

	def validate_formula(self):
		if not self.formula:
			return

		# Dry-run the formula with dummy values to catch syntax errors
		# and disallowed constructs (imports, attribute access on
		# builtins, etc.) at save time rather than at payroll time.
		try:
			evaluate_formula(
				self.formula,
				context={"base": 1000.0, "gross": 1500.0, "employee": None, "days_in_month": 30},
			)
		except Exception as e:
			frappe.throw(
				_("Formula could not be evaluated: {0}").format(frappe.utils.escape_html(str(e)))
			)


def evaluate_formula(formula: str, context: dict) -> float:
	"""Evaluate a Salary Component formula string inside Frappe's
	restricted sandbox (no imports, no filesystem/network access).

	`context` must only contain keys from ALLOWED_FORMULA_VARS; any
	other keys are silently ignored to keep the sandbox surface small
	and predictable across every caller (Salary Template, Employee
	Salary Card, Payroll Wizard).
	"""
	safe_context = {k: v for k, v in context.items() if k in ALLOWED_FORMULA_VARS}

	local_vars = {"result": 0}
	safe_exec(
		f"result = {formula}",
		_globals={},
		_locals={**safe_context, **local_vars},
		restrict_commit_rollback=True,
	)
	return local_vars.get("result", 0)


@frappe.whitelist()
def test_formula(formula: str, context: dict | str | None = None) -> float:
	"""Whitelisted wrapper around `evaluate_formula` used by the
	"Test Formula" button in salary_component.js. Accepts context as a
	dict (API callers) or JSON string (frappe.call from the browser).
	"""
	if isinstance(context, str):
		context = frappe.parse_json(context)
	return evaluate_formula(formula, context or {})


@frappe.whitelist()
def get_active_components(component_type: str | None = None, company: str | None = None) -> list[dict]:
	"""Return active Salary Components, optionally filtered by type
	(Allowance/Deduction) and Company, ordered by Priority. Used by
	Salary Template and Employee Salary Card to populate their
	component tables.
	"""
	filters = {"status": "Active"}
	if component_type:
		filters["component_type"] = component_type

	components = frappe.get_all(
		"Salary Component",
		filters=filters,
		fields=[
			"name",
			"component_name",
			"component_name_ar",
			"component_type",
			"default_value",
			"formula",
			"priority",
			"company",
			"is_taxable",
			"include_in_gosi",
			"include_in_eos",
		],
		order_by="priority asc, component_name asc",
	)

	if company:
		components = [c for c in components if not c.company or c.company == company]

	return components
