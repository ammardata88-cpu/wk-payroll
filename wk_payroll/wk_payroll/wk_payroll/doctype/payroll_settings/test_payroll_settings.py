# Copyright (c) 2026, WK Payroll and Contributors
# See license.txt

import frappe
from frappe.tests.utils import FrappeTestCase

from wk_payroll.wk_payroll.doctype.payroll_settings.payroll_settings import get_payroll_days


class TestPayrollSettings(FrappeTestCase):
	def setUp(self):
		self.settings = frappe.get_single("Payroll Settings")

	def tearDown(self):
		frappe.db.rollback()

	def test_default_payroll_days_is_thirty(self):
		self.settings.payroll_days_default = None
		self.settings.loan_priority = 1
		self.settings.deduction_priority = 2
		self.settings.save()
		self.assertEqual(self.settings.payroll_days_default, 30)

	def test_get_payroll_days_helper_returns_setting(self):
		self.settings.payroll_days_default = 30
		self.settings.loan_priority = 1
		self.settings.deduction_priority = 2
		self.settings.save()
		frappe.clear_cache(doctype="Payroll Settings")
		self.assertEqual(get_payroll_days(), 30)

	def test_loan_and_deduction_priority_must_differ(self):
		self.settings.loan_priority = 1
		self.settings.deduction_priority = 1
		with self.assertRaises(frappe.ValidationError):
			self.settings.save()

	def test_duplicate_company_in_payroll_accounts_rejected(self):
		self.settings.loan_priority = 1
		self.settings.deduction_priority = 2
		company = frappe.db.get_value("Company", {}, "name") or "_Test Company"
		self.settings.append(
			"payroll_accounts",
			{"company": company, "employee_payable_account": None},
		)
		self.settings.append(
			"payroll_accounts",
			{"company": company, "employee_payable_account": None},
		)
		with self.assertRaises(frappe.ValidationError):
			self.settings.save()
