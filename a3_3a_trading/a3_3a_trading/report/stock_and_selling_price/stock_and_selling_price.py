"""Stock in every warehouse with the selling price. Deliberately has no cost or purchase price."""

import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	price_list = filters.price_list or frappe.db.get_single_value("Selling Settings", "selling_price_list")
	warehouses = frappe.get_all(
		"Warehouse",
		filters={"is_group": 0, "disabled": 0, "company": filters.company or frappe.defaults.get_user_default("Company"), "name": ["not like", "%Transit%"]},
		pluck="name",
		order_by="name",
	)
	if filters.warehouse:
		warehouses = [w for w in warehouses if w == filters.warehouse]

	columns = [
		{"label": _("Item Code"), "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 165},
		{"label": _("Item Name"), "fieldname": "item_name", "fieldtype": "Data", "width": 110},
		{"label": _("Description"), "fieldname": "description", "fieldtype": "Data", "width": 190},
		{"label": _("Item Group"), "fieldname": "item_group", "fieldtype": "Link", "options": "Item Group", "width": 95},
		{"label": _("UOM"), "fieldname": "stock_uom", "fieldtype": "Data", "width": 60},
		{"label": _("Selling Price"), "fieldname": "selling_price", "fieldtype": "Currency", "width": 110},
	]
	for wh in warehouses:
		columns.append({"label": wh.rsplit(" - ", 1)[0], "fieldname": frappe.scrub(wh), "fieldtype": "Float", "width": 85})
	columns.append({"label": _("Total Qty"), "fieldname": "total_qty", "fieldtype": "Float", "width": 85})

	item_filters = {"disabled": 0, "is_sales_item": 1}
	if filters.item_code:
		item_filters["name"] = filters.item_code
	if filters.item_group:
		item_filters["item_group"] = filters.item_group
	items = frappe.get_all(
		"Item", filters=item_filters, fields=["name as item_code", "item_name", "description", "item_group", "stock_uom"], order_by="item_name"
	)
	if not items:
		return columns, []

	codes = [d.item_code for d in items]
	# Read as the system: the salesman has no access to Bin or Item Price, and sees only qty and price here.
	qty = {}
	for b in frappe.get_all("Bin", filters={"item_code": ["in", codes], "warehouse": ["in", warehouses or [""]]}, fields=["item_code", "warehouse", "actual_qty"]):
		qty[(b.item_code, b.warehouse)] = b.actual_qty
	prices = dict(
		frappe.get_all("Item Price", filters={"item_code": ["in", codes], "price_list": price_list, "selling": 1}, fields=["item_code", "price_list_rate"], as_list=1)
	)

	data = []
	for it in items:
		row = dict(it, selling_price=prices.get(it.item_code, 0))
		row["description"] = frappe.utils.strip_html(it.description or "")
		total = 0
		for wh in warehouses:
			row[frappe.scrub(wh)] = q = qty.get((it.item_code, wh), 0)
			total += q
		row["total_qty"] = total
		if filters.in_stock_only and not total:
			continue
		data.append(row)
	return columns, data
