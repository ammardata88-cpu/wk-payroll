// Copyright (c) 2026, WK Payroll and contributors
// For license information, please see license.txt

frappe.ui.form.on("Salary Component", {
	refresh(frm) {
		if (frm.doc.formula) {
			frm.add_custom_button(__("Test Formula"), () => test_formula(frm));
		}
	},

	formula(frm) {
		frm.dirty();
	},
});

function test_formula(frm) {
	frappe.prompt(
		[
			{ fieldname: "base", label: __("Base"), fieldtype: "Currency", default: 6000 },
			{ fieldname: "gross", label: __("Gross"), fieldtype: "Currency", default: 7500 },
			{ fieldname: "days_in_month", label: __("Days in Month"), fieldtype: "Int", default: 30 },
		],
		(values) => {
			frappe.call({
				method: "wk_payroll.wk_payroll.doctype.salary_component.salary_component.test_formula",
				args: { formula: frm.doc.formula, context: values },
				callback: (r) => {
					frappe.msgprint(__("Result: {0}", [r.message]));
				},
			});
		},
		__("Test Formula"),
		__("Evaluate")
	);
}
