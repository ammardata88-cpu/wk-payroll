"""Installation and migration lifecycle hooks for WK Payroll.

These functions are wired up in hooks.py and are called automatically by
the Frappe framework during `bench install-app`, `bench uninstall-app`
and `bench migrate`. Keep this module free of doctype-specific business
logic - it should only ensure the app's baseline configuration exists.
"""

from __future__ import annotations

import frappe
from frappe import _

DEFAULT_ROLES = [
	"Payroll User",
	"Payroll Officer",
	"Payroll Manager",
	"HR Officer",
	"HR Manager",
	"Finance User",
	"Finance Manager",
	"Auditor",
]


def before_install():
	"""Sanity-check that required apps are installed before we proceed."""
	required = {"erpnext", "hrms"}
	installed = set(frappe.get_installed_apps())
	missing = required - installed
	if missing:
		frappe.throw(
			_(
				"WK Payroll requires the following app(s) to be installed first: {0}"
			).format(", ".join(sorted(missing)))
		)


def after_install():
	"""Create baseline roles and a default Payroll Settings singleton."""
	_create_roles()
	_create_default_payroll_settings()
	frappe.db.commit()  # nosemgrep - required once after bulk setup inserts


def after_uninstall():
	"""WK Payroll intentionally does NOT delete Payroll Settings data or
	roles on uninstall, since removing the app should not destroy
	historical payroll records. Nothing to do here by design."""
	pass


def after_migrate():
	"""Idempotent re-sync of anything that must always be present after
	a migrate (e.g. if a role was deleted by mistake)."""
	_create_roles()


def _create_roles():
	for role in DEFAULT_ROLES:
		if not frappe.db.exists("Role", role):
			frappe.get_doc(
				{
					"doctype": "Role",
					"role_name": role,
					"desk_access": 1,
				}
			).insert(ignore_permissions=True)


def _create_default_payroll_settings():
	"""Payroll Settings is a Single doctype - ensure the default
	Payroll Days (30) is set the first time the app is installed."""
	if not frappe.db.exists("DocType", "Payroll Settings"):
		return

	settings = frappe.get_single("Payroll Settings")
	if not settings.get("payroll_days_default"):
		settings.payroll_days_default = 30
		settings.round_method = "Round Off"
		settings.attendance_source = "Attendance"
		settings.auto_journal_entry = 1
		settings.auto_submit = 0
		settings.allow_manual_adjustment = 1
		settings.flags.ignore_mandatory = True
		settings.save(ignore_permissions=True)
