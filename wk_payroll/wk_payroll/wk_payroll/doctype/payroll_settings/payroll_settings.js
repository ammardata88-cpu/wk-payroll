// Copyright (c) 2026, WK Payroll and contributors
// For license information, please see license.txt

frappe.ui.form.on("Payroll Settings", {
	refresh(frm) {
		frm.set_intro(
			__(
				"These settings apply to every company in this system. Payroll Days " +
					"(default 30) drives every Daily Salary calculation - changing it " +
					"affects all future payroll runs."
			),
			"blue"
		);

		if (frm.doc.payroll_days_default != 30) {
			frm.dashboard.add_indicator(
				__("Non-standard Payroll Days: {0}", [frm.doc.payroll_days_default]),
				"orange"
			);
		}
	},

	payroll_days_default(frm) {
		if (frm.doc.payroll_days_default && frm.doc.payroll_days_default != 30) {
			frappe.show_alert(
				{
					message: __(
						"You are changing the fixed payroll month away from the standard 30 days."
					),
					indicator: "orange",
				},
				7
			);
		}
	},
});
