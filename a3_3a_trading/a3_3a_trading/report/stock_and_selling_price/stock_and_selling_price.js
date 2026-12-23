frappe.query_reports["Stock and Selling Price"] = {
	filters: [
		{ fieldname: "company", label: __("Company"), fieldtype: "Link", options: "Company", default: frappe.defaults.get_user_default("Company"), reqd: 1 },
		{ fieldname: "warehouse", label: __("Warehouse"), fieldtype: "Link", options: "Warehouse" },
		{ fieldname: "item_code", label: __("Item"), fieldtype: "Link", options: "Item" },
		{ fieldname: "item_group", label: __("Item Group"), fieldtype: "Link", options: "Item Group" },
		{ fieldname: "price_list", label: __("Price List"), fieldtype: "Link", options: "Price List", get_query: () => ({ filters: { selling: 1 } }) },
		{ fieldname: "in_stock_only", label: __("In Stock Only"), fieldtype: "Check" },
	],
};
