"""Sample walkthrough of Routes A, B and C, run as the real users, with asserts on every rule.
Doubles as the self-check. Sample data only, never production. Safe to run again.

bench --site <site> execute a3_3a_trading.setup.walkthrough.run
"""

import frappe
from frappe.utils import add_days, flt, nowdate

from a3_3a_trading.setup.configure import ABBR, COMPANY
from a3_3a_trading.setup.demo import DOMAIN

DAMMAM, JEDDAH, RIYADH, TRANSIT = (f"{w} - {ABBR}" for w in ("Dammam", "Jeddah", "Riyadh", "Goods In Transit"))


def u(name):
	return f"{name}@{DOMAIN}"


def as_user(user):
	frappe.set_user(u(user) if "@" not in user else user)


def run():
	check_items()
	check_customer_visibility()
	so_a, so_b, so_c = sales_orders()
	check_order_privacy(so_c)
	route_c()
	deliver_and_invoice(so_a, so_b, so_c)
	check_report(so_a, so_b, so_c)
	frappe.set_user("Administrator")
	frappe.db.commit()
	print("Walkthrough done, all checks passed:", so_a, so_b, so_c)


def check_items():
	from a3_3a_trading.item_code import change_series

	codes = set(frappe.get_all("Item", pluck="name"))
	assert {"AW-0001", "AW-0002", "AW-0003", "TR-0001", "NP-0001"} <= codes, codes
	assert frappe.db.get_value("Item Code Series", "AW", "next_code") == "AW-0004"

	# Gap filling: AW-0004 and AW-0005 are made, AW-0004 moves to NP, so the next AW is AW-0004 again.
	def new_item(series, name):
		return frappe.get_doc({"doctype": "Item", "custom_item_code_series": series, "item_name": name,
			"item_group": "Products", "stock_uom": "Nos"}).insert().name

	a, b = new_item("AW", "Check item A"), new_item("AW", "Check item B")
	assert (a, b) == ("AW-0004", "AW-0005"), (a, b)
	moved = change_series(a, "NP")
	assert moved == "NP-0002" and frappe.db.get_value("Item", moved, "item_name") == "Check item A", moved
	assert frappe.db.get_value("Item Code Series", "AW", "next_code") == "AW-0004"
	c = new_item("AW", "Check item C")
	assert c == "AW-0004", c
	assert frappe.db.get_value("Item Code Series", "AW", "next_code") == "AW-0006"
	for name in (moved, b, c):
		frappe.delete_doc("Item", name)
	assert frappe.db.get_value("Item Code Series", "AW", "next_code") == "AW-0004"
	assert frappe.db.get_value("Item Code Series", "NP", "next_code") == "NP-0002"


def check_customer_visibility():
	as_user("salesman1")
	s1 = set(frappe.get_list("Customer", pluck="name"))
	as_user("salesman2")
	s2 = set(frappe.get_list("Customer", pluck="name"))
	as_user("salesman3")
	s3 = set(frappe.get_list("Customer", pluck="name"))
	assert s1 == {"Customer A", "Customer B", "Customer D"}, s1
	assert s2 == {"Customer C"}, s2
	assert s3 == {"Customer D"}, s3
	as_user("salesman2")
	assert not frappe.has_permission("Customer", "read", doc="Customer A")
	# No accounts, no stock documents, no cost
	for dt in ("GL Entry", "Journal Entry", "Payment Entry", "Delivery Note", "Stock Entry", "Item Price", "Bin"):
		assert not frappe.has_permission(dt, "read"), dt
	assert not frappe.has_permission("Sales Invoice", "create")
	assert not frappe.has_permission("Customer", "create")
	frappe.set_user("Administrator")


def find_so(po_no):
	return frappe.db.get_value("Sales Order", {"po_no": po_no, "docstatus": 1})


def new_selling_doc(doctype, customer, warehouse, item_code, qty, po_no=None):
	doc = frappe.get_doc(
		{
			"doctype": doctype,
			"company": COMPANY,
			"transaction_date": nowdate(),
			"delivery_date": add_days(nowdate(), 3),
			"set_warehouse": warehouse,
			"po_no": po_no,
			"selling_price_list": frappe.db.get_single_value("Selling Settings", "selling_price_list"),
			**({"quotation_to": "Customer", "party_name": customer} if doctype == "Quotation" else {"customer": customer}),
			"items": [{"item_code": item_code, "qty": qty, "warehouse": warehouse, "delivery_date": add_days(nowdate(), 3)}],
		}
	)
	doc.set_missing_values()
	if doctype == "Sales Order":
		# The form fills this when the customer is picked (get_party_details); a direct insert does not.
		for t in frappe.get_all("Sales Team", filters={"parenttype": "Customer", "parent": customer}, fields=["sales_person", "allocated_percentage"]):
			doc.append("sales_team", t)
	return doc


def sales_orders():
	from erpnext.selling.doctype.quotation.quotation import make_sales_order

	aw1 = "AW-0001"
	# Route A: Salesman 1, quotation -> order for Customer A, supplied from Jeddah.
	so_a = find_so("SAMPLE-ROUTE-A")
	if not so_a:
		as_user("salesman1")
		qtn = new_selling_doc("Quotation", "Customer A", JEDDAH, aw1, 10).insert()
		qtn.submit()
		so = make_sales_order(qtn.name)
		so.update({"delivery_date": add_days(nowdate(), 3), "po_no": "SAMPLE-ROUTE-A", "set_warehouse": JEDDAH})
		for d in so.items:
			d.delivery_date, d.warehouse = so.delivery_date, JEDDAH
		so.insert()
		so.submit()
		so_a = so.name

	# Route B: Salesman 1 sells to his Jeddah customer B, Dammam supplies at Dammam's average cost.
	so_b = find_so("SAMPLE-ROUTE-B")
	if not so_b:
		as_user("salesman1")
		so = new_selling_doc("Sales Order", "Customer B", DAMMAM, aw1, 10, "SAMPLE-ROUTE-B").insert()
		assert flt(so.items[0].valuation_rate) == 80, so.items[0].valuation_rate
		assert flt(so.items[0].rate) == 100, so.items[0].rate
		so.submit()
		so_b = so.name

	# Salesman 2's own order from Riyadh.
	so_c = find_so("SAMPLE-SALESMAN-2")
	if not so_c:
		as_user("salesman2")
		so = new_selling_doc("Sales Order", "Customer C", RIYADH, "AW-0003", 10, "SAMPLE-SALESMAN-2").insert()
		so.submit()
		so_c = so.name
	frappe.set_user("Administrator")
	return so_a, so_b, so_c


def check_order_privacy(so_c):
	as_user("salesman1")
	assert not frappe.has_permission("Sales Order", "read", doc=so_c), "salesman1 must not see salesman2's order"
	assert so_c not in frappe.get_list("Sales Order", pluck="name")
	try:
		new_selling_doc("Sales Order", "Customer C", JEDDAH, "AW-0001", 1).insert()
		raise AssertionError("salesman1 created an order for salesman2's customer")
	except frappe.PermissionError:
		frappe.clear_messages()
	# Cost is hidden from the salesman even on his own order.
	so = frappe.get_doc("Sales Order", find_so("SAMPLE-ROUTE-B"))
	so.apply_fieldlevel_read_permissions()
	assert so.items[0].get("valuation_rate") is None and so.items[0].get("gross_profit") is None
	# Submitted: he cannot change or cancel it.
	assert not frappe.has_permission("Sales Order", "cancel", doc=so.name)
	frappe.set_user("Administrator")


def route_c():
	"""Jeddah requests 10 of AW-0001 from Dammam; SAR 50 transport goes into Jeddah's cost."""
	from erpnext.stock.doctype.material_request.material_request import make_in_transit_stock_entry
	from erpnext.stock.doctype.stock_entry.stock_entry import make_stock_in_entry

	aw1 = "AW-0001"
	if frappe.db.exists("Material Request", {"docstatus": 1, "title": "SAMPLE-ROUTE-C"}):
		return
	as_user("warehouse.jeddah")
	mr = frappe.get_doc(
		{
			"doctype": "Material Request",
			"title": "SAMPLE-ROUTE-C",
			"material_request_type": "Material Transfer",
			"company": COMPANY,
			"schedule_date": add_days(nowdate(), 2),
			"set_from_warehouse": DAMMAM,
			"set_warehouse": JEDDAH,
			"items": [{"item_code": aw1, "qty": 10, "from_warehouse": DAMMAM, "warehouse": JEDDAH, "schedule_date": add_days(nowdate(), 2)}],
		}
	).insert()
	mr.submit()

	as_user("warehouse.dammam")
	se = make_in_transit_stock_entry(mr.name, TRANSIT)
	se.insert()
	se.submit()

	# Transport goes on the receiving entry only: End Transit copies the sending entry's
	# additional costs, so entering it on both would count it twice.
	as_user("warehouse.jeddah")
	se_in = make_stock_in_entry(se.name)
	se_in.append(
		"additional_costs",
		{"expense_account": f"Expenses Included In Valuation - {ABBR}", "description": "Transport Dammam to Jeddah", "amount": 50},
	)
	se_in.insert()
	se_in.submit()
	frappe.set_user("Administrator")

	dam = frappe.db.get_value("Bin", {"item_code": aw1, "warehouse": DAMMAM}, ["actual_qty", "valuation_rate"])
	jed = frappe.db.get_value("Bin", {"item_code": aw1, "warehouse": JEDDAH}, ["actual_qty", "valuation_rate"])
	assert (flt(dam[0]), flt(dam[1], 2)) == (90, 80), dam
	assert (flt(jed[0]), flt(jed[1], 2)) == (30, 88.33), jed


def deliver_and_invoice(so_a, so_b, so_c):
	from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
	from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note
	from erpnext.stock.doctype.delivery_note.delivery_note import make_sales_invoice

	for so, user in ((so_b, "warehouse.dammam"), (so_a, "warehouse.jeddah"), (so_c, "manager")):
		if frappe.db.get_value("Sales Order", so, "per_delivered") >= 100:
			continue
		as_user(user)
		dn = make_delivery_note(so)
		dn.insert()
		dn.submit()
		as_user("manager")
		si = make_sales_invoice(dn.name)
		si.insert()
		si.submit()
		if so == so_b:
			pe = get_payment_entry("Sales Invoice", si.name)
			pe.reference_no, pe.reference_date = "SAMPLE", nowdate()
			pe.insert()
			pe.submit()
	frappe.set_user("Administrator")

	# Salesman sees the invoice of his own customer, not the other salesman's.
	as_user("salesman1")
	invoices = set(frappe.get_list("Sales Invoice", pluck="customer"))
	assert invoices == {"Customer A", "Customer B"}, invoices
	frappe.set_user("Administrator")


def check_report(so_a, so_b, so_c):
	from a3_3a_trading.a3_3a_trading.report.salesman_profit.salesman_profit import execute

	as_user("manager")
	f = {"company": COMPANY, "from_date": f"{nowdate()[:4]}-01-01", "to_date": f"{nowdate()[:4]}-12-31"}
	rows = {r["sales_order"]: r for r in execute(f)[1]}
	assert flt(rows[so_b]["cost"], 2) == 800 and flt(rows[so_b]["gross_profit"], 2) == 200, rows[so_b]
	assert flt(rows[so_a]["cost"], 2) == 883.33, rows[so_a]
	by_sp = {r["sales_person"]: r for r in execute(dict(f, group_by="Salesman"))[1]}
	assert flt(by_sp["Salesman 1"]["expenses"]) == 120, by_sp["Salesman 1"]
	assert flt(by_sp["Salesman 2"]["expenses"]) == 60, by_sp["Salesman 2"]
	frappe.set_user("Administrator")
