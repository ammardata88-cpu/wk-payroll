from . import __version__ as app_version

app_name = "wk_payroll"
app_title = "WK Payroll"
app_publisher = "WK Payroll"
app_description = "Modern, wizard-based Payroll Management System for ERPNext v15"
app_email = "support@example.com"
app_license = "MIT"
app_icon = "octicon octicon-briefcase"
app_color = "#2e7d32"

required_apps = ["frappe", "erpnext", "hrms"]

# Includes in <head>
# ------------------
app_include_css = "/assets/wk_payroll/css/wk_payroll.css"
app_include_js = "/assets/wk_payroll/js/wk_payroll.js"

# include js/css files in header of web template
# web_include_css = "/assets/wk_payroll/css/wk_payroll.css"
# web_include_js = "/assets/wk_payroll/js/wk_payroll.js"

# Home Pages
# ----------
# application home page (will override Website Settings)
# home_page = "login"

# Website user home page (by Role)
# role_home_page = {
# 	"Payroll Manager": "wk-payroll-dashboard"
# }

# Generators
# ----------
# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Fixtures - exported/synced on `bench export-fixtures`
# ------------------------------------------------------
fixtures = [
	{"dt": "Role", "filters": [["role_name", "like", "Payroll %"]]},
	{"dt": "Custom Field", "filters": [["module", "=", "WK Payroll"]]},
	{"dt": "Workflow", "filters": [["name", "like", "WK %"]]},
	{"dt": "Workflow State"},
	{"dt": "Workflow Action Master"},
]

# Document Events
# ---------------
# hook on document methods and events
doc_events = {
	"Attendance": {
		"on_submit": "wk_payroll.wk_payroll.utils.attendance.on_attendance_submit",
		"on_cancel": "wk_payroll.wk_payroll.utils.attendance.on_attendance_cancel",
	},
	"Employee Checkin": {
		"after_insert": "wk_payroll.wk_payroll.utils.attendance.on_checkin",
	},
	"*": {
		"on_change": "wk_payroll.wk_payroll.utils.audit.log_change",
	},
}

# Scheduled Tasks
# ---------------
scheduler_events = {
	"daily": [
		"wk_payroll.wk_payroll.utils.notifications.check_loans_ending",
		"wk_payroll.wk_payroll.utils.notifications.check_deductions_ending",
		"wk_payroll.wk_payroll.utils.notifications.check_missing_attendance",
	],
	"cron": {
		# Run payroll readiness check at 06:00 every day
		"0 6 * * *": [
			"wk_payroll.wk_payroll.utils.notifications.check_payroll_readiness"
		]
	},
}

# Permission Query Conditions
# ---------------------------
permission_query_conditions = {
	"Employee Salary Card": "wk_payroll.wk_payroll.utils.permissions.employee_salary_card_query",
	"Employee Loan Request": "wk_payroll.wk_payroll.utils.permissions.employee_loan_request_query",
	"Employee Deduction": "wk_payroll.wk_payroll.utils.permissions.employee_deduction_query",
}

has_permission = {
	"Employee Salary Card": "wk_payroll.wk_payroll.utils.permissions.has_permission_salary_card",
}

# Installation
# ------------
before_install = "wk_payroll.install.before_install"
after_install = "wk_payroll.install.after_install"

# Uninstallation
# ------------
# before_uninstall = "wk_payroll.uninstall.before_uninstall"
after_uninstall = "wk_payroll.install.after_uninstall"

# Migration hooks
# ---------------
after_migrate = "wk_payroll.install.after_migrate"

# Jinja
# -----
# jinja = {
# 	"methods": [],
# 	"filters": []
# }

# Testing
# -------
# before_tests = "wk_payroll.install.before_tests"

# Override Whitelisted Methods
# -----------------------------
# override_whitelisted_methods = {}

# each change in the DocType needs to be tracked (Versioning) automatically
# via `track_changes: 1` on each doctype json - configured per-doctype.
