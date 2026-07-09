"""Permission Query Conditions and row-level permission checks
(Module 20 - Security / Module 22 - Multi Company).

Company-level row restriction: a user should only see payroll records
for companies they have been explicitly permitted to (via Frappe's
standard "User Permission" on the Company doctype). Administrator and
users holding "Payroll Manager" or "HR Manager" bypass the restriction
and see all companies, matching how ERPNext's own HR module treats
those roles.
"""

from __future__ import annotations

import frappe

UNRESTRICTED_ROLES = {"Administrator", "System Manager", "Payroll Manager", "HR Manager"}


def _user_allowed_companies(user: str) -> list[str]:
	return [
		perm.for_value
		for perm in frappe.get_all(
			"User Permission",
			filters={"user": user, "allow": "Company"},
			fields=["for_value"],
		)
	]


def _company_query_for(doctype: str, user: str | None = None) -> str:
	"""Shared implementation: restrict rows of `doctype` (which must have
	a `company` field) to companies the user has User Permission for.
	Returns an empty string (no restriction) for unrestricted roles or
	users with no Company user-permissions configured.
	"""
	user = user or frappe.session.user
	if user == "Administrator":
		return ""

	roles = set(frappe.get_roles(user))
	if roles & UNRESTRICTED_ROLES:
		return ""

	allowed = _user_allowed_companies(user)
	if not allowed:
		return ""

	companies = ", ".join(frappe.db.escape(c) for c in allowed)
	return f"`tab{doctype}`.`company` in ({companies})"


def company_query(user: str | None = None) -> str:
	"""Kept for backwards compatibility / direct calls where the caller
	already knows the doctype context is unambiguous. Doctype-specific
	wrappers below are what should be registered in hooks.py.
	"""
	return ""


def employee_loan_request_query(user: str | None = None) -> str:
	return _company_query_for("Employee Loan Request", user)


def employee_deduction_query(user: str | None = None) -> str:
	return _company_query_for("Employee Deduction", user)


def employee_salary_card_query(user: str | None = None) -> str:
	"""Employee Salary Card additionally restricts a plain 'Employee'
	role (self-service) to only their own salary card."""
	user = user or frappe.session.user
	if user == "Administrator":
		return ""

	roles = set(frappe.get_roles(user))
	if roles & (UNRESTRICTED_ROLES | {"Payroll Officer", "HR Officer"}):
		return _company_query_for("Employee Salary Card", user)

	employee = frappe.db.get_value("Employee", {"user_id": user}, "name")
	if not employee:
		return "1=0"

	return f"`tabEmployee Salary Card`.`employee` = {frappe.db.escape(employee)}"


def has_permission_salary_card(doc, user: str | None = None) -> bool:
	user = user or frappe.session.user
	if user == "Administrator":
		return True

	roles = set(frappe.get_roles(user))
	if roles & UNRESTRICTED_ROLES or roles & {"Payroll Officer", "HR Officer"}:
		return True

	employee = frappe.db.get_value("Employee", {"user_id": user}, "name")
	return bool(employee) and doc.employee == employee
