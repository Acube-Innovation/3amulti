frappe.query_reports["Salesman Profit"] = {
	filters: [
		{ fieldname: "company", label: __("Company"), fieldtype: "Link", options: "Company", default: frappe.defaults.get_user_default("Company"), reqd: 1 },
		{ fieldname: "from_date", label: __("From Date"), fieldtype: "Date", default: frappe.datetime.year_start(), reqd: 1 },
		{ fieldname: "to_date", label: __("To Date"), fieldtype: "Date", default: frappe.datetime.year_end(), reqd: 1 },
		{ fieldname: "group_by", label: __("View"), fieldtype: "Select", options: "Sales Order\nSalesman", default: "Sales Order" },
		{ fieldname: "sales_person", label: __("Salesman"), fieldtype: "Link", options: "Sales Person" },
		{ fieldname: "warehouse", label: __("Source Warehouse"), fieldtype: "Link", options: "Warehouse" },
		{ fieldname: "customer", label: __("Customer"), fieldtype: "Link", options: "Customer" },
	],
};
