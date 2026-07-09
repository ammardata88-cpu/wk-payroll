# Copyright (c) 2026, WK Payroll and Contributors
# See license.txt

import frappe
from frappe.tests.utils import FrappeTestCase

from wk_payroll.wk_payroll.doctype.salary_component.salary_component import evaluate_formula

TEST_COMPONENT = "_Test Transportation Allowance"


class TestSalaryComponent(FrappeTestCase):
	def tearDown(self):
		frappe.db.rollback()

	def _make(self, **kwargs):
		doc = frappe.get_doc(
			{
				"doctype": "Salary Component",
				"component_name": TEST_COMPONENT,
				"component_type": "Allowance",
				"status": "Active",
				**kwargs,
			}
		)
		doc.insert()
		return doc

	def test_flat_default_value_component(self):
		doc = self._make(default_value=500)
		self.assertEqual(doc.default_value, 500)

	def test_valid_formula_saves(self):
		doc = self._make(formula="base * 0.10")
		self.assertEqual(doc.formula, "base * 0.10")

	def test_invalid_formula_is_rejected(self):
		with self.assertRaises(frappe.ValidationError):
			self._make(formula="__import__('os').system('echo hi')")

	def test_evaluate_formula_uses_only_allowed_vars(self):
		result = evaluate_formula(
			"base * 0.25", {"base": 4000, "gross": 5000, "employee": None, "days_in_month": 30}
		)
		self.assertEqual(result, 1000.0)

	def test_evaluate_formula_ignores_unknown_context_keys(self):
		# `secret` is not in ALLOWED_FORMULA_VARS and must not leak into the sandbox
		result = evaluate_formula("base + 1", {"base": 10, "secret": 99999})
		self.assertEqual(result, 11)
