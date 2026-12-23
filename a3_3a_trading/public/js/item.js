frappe.ui.form.on("Item", {
	refresh(frm) {
		if (frm.is_new()) {
			frm.set_df_property("item_code", "hidden", 1);
			return;
		}
		frm.set_df_property("item_code", "hidden", 0);
		if (!frm.doc.custom_item_code_series || !frm.perm[0]?.write) return;
		frm.add_custom_button(__("Change Code Series"), () => {
			frappe.prompt(
				{
					fieldname: "series",
					label: __("New Item Code Series"),
					fieldtype: "Link",
					options: "Item Code Series",
					reqd: 1,
					get_query: () => ({ filters: { name: ["!=", frm.doc.custom_item_code_series] } }),
				},
				({ series }) =>
					frappe
						.xcall("a3_3a_trading.item_code.change_series", { item_code: frm.doc.name, series })
						.then((name) => {
							frappe.show_alert({ message: __("Item code is now {0}", [name]), indicator: "green" });
							frappe.set_route("Form", "Item", name);
						}),
				__("Change Code Series"),
				__("Change")
			);
		});
	},
});
