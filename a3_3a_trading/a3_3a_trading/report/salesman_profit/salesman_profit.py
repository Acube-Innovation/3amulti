"""Gross profit per sales order and per salesman, less the salesman's own expenses.

Cost = actual stock value that left the warehouse for the order (Stock Ledger, at the warehouse's
average cost at delivery); lines not yet delivered use the order's valuation rate as an estimate.
A customer with two salesmen splits sales, cost and profit by the Sales Team allocation %."""

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	f = frappe._dict(filters or {})
	lines = get_order_lines(f)
	by_salesman = f.group_by == "Salesman"
	rows = group_by_salesman(lines, f) if by_salesman else group_by_order(lines)
	if rows:
		rows.append(total_row(rows, "sales_person" if by_salesman else "sales_order"))
	return (salesman_columns() if by_salesman else order_columns()), rows


def total_row(rows, label_field):
	# Built here, not by add_total_row, which would average GP % instead of recomputing it.
	total = {label_field: _("Total"), "bold": 1}
	for key in ("sales", "cost", "expenses"):
		total[key] = sum(flt(r.get(key)) for r in rows)
	add_gp(total)
	if "expenses" in rows[0]:
		total["profit"] = total["gross_profit"] - total["expenses"]
	else:
		total.pop("expenses")
	return total


def get_order_lines(f):
	cond, args = ["so.docstatus = 1", "so.company = %(company)s", "so.transaction_date between %(from_date)s and %(to_date)s"], dict(f)
	if f.customer:
		cond.append("so.customer = %(customer)s")
	if f.warehouse:
		cond.append("soi.warehouse = %(warehouse)s")
	items = frappe.db.sql(
		f"""select so.name sales_order, so.customer, so.transaction_date, soi.name so_detail, soi.warehouse,
			soi.base_net_amount, (soi.qty - soi.delivered_qty) * soi.conversion_factor pending_qty, soi.valuation_rate
		from `tabSales Order` so join `tabSales Order Item` soi on soi.parent = so.name
		where {" and ".join(cond)}""",
		args,
		as_dict=1,
	)
	if not items:
		return []

	details = [d.so_detail for d in items]
	# Actual cost of goods delivered against each order line (Delivery Notes, and invoices that move stock).
	delivered = dict(
		frappe.db.sql(
			"""select x.so_detail, -sum(sle.stock_value_difference)
			from (select name, so_detail from `tabDelivery Note Item` where so_detail in %(d)s and docstatus = 1
				union all select name, so_detail from `tabSales Invoice Item` where so_detail in %(d)s and docstatus = 1) x
			join `tabStock Ledger Entry` sle on sle.voucher_detail_no = x.name and sle.is_cancelled = 0
			group by x.so_detail""",
			{"d": details},
		)
	)
	team = {}
	for t in frappe.db.sql(
		"""select parent, sales_person, allocated_percentage from `tabSales Team`
		where parenttype = 'Sales Order' and parent in %(p)s""",
		{"p": list({d.sales_order for d in items})},
		as_dict=1,
	):
		team.setdefault(t.parent, []).append(t)

	lines = []
	for d in items:
		cost = flt(delivered.get(d.so_detail)) + max(flt(d.pending_qty), 0) * flt(d.valuation_rate)
		for t in team.get(d.sales_order) or [frappe._dict(sales_person=_("Not Assigned"), allocated_percentage=100)]:
			if f.sales_person and t.sales_person != f.sales_person:
				continue
			share = flt(t.allocated_percentage) / 100
			lines.append(dict(d, sales_person=t.sales_person, sales=flt(d.base_net_amount) * share, cost=cost * share))
	return lines


def group_by_order(lines):
	out = {}
	for d in lines:
		r = out.setdefault((d["sales_order"], d["sales_person"]), dict(
			sales_order=d["sales_order"], transaction_date=d["transaction_date"], sales_person=d["sales_person"],
			customer=d["customer"], warehouse=set(), sales=0, cost=0))
		r["warehouse"].add((d["warehouse"] or "").rsplit(" - ", 1)[0])
		r["sales"] += d["sales"]
		r["cost"] += d["cost"]
	rows = []
	for r in out.values():
		r["warehouse"] = ", ".join(sorted(r["warehouse"]))
		rows.append(add_gp(r))
	rows.sort(key=lambda r: (r["transaction_date"], r["sales_order"]))
	return rows


def group_by_salesman(lines, f):
	out = {}
	for d in lines:
		r = out.setdefault(d["sales_person"], dict(sales_person=d["sales_person"], sales=0, cost=0))
		r["sales"] += d["sales"]
		r["cost"] += d["cost"]
	if f.sales_person:
		out.setdefault(f.sales_person, dict(sales_person=f.sales_person, sales=0, cost=0))
	rows = []
	for sp, r in sorted(out.items()):
		add_gp(r)
		r["cost_center"] = salesman_cost_center(sp)
		r["expenses"] = get_expenses(r["cost_center"], f)
		r["profit"] = r["gross_profit"] - r["expenses"]
		rows.append(r)
	return rows


def add_gp(r):
	r["gross_profit"] = r["sales"] - r["cost"]
	r["gp_percent"] = r["gross_profit"] / r["sales"] * 100 if r["sales"] else 0
	return r


def salesman_cost_center(sales_person):
	employee = frappe.db.get_value("Sales Person", sales_person, "employee")
	return employee and frappe.db.get_value("Employee", employee, "custom_cost_center")


def get_expenses(cost_center, f):
	if not cost_center:
		return 0
	return flt(
		frappe.db.sql(
			"""select sum(gle.debit - gle.credit) from `tabGL Entry` gle
			join `tabAccount` acc on acc.name = gle.account
			where acc.root_type = 'Expense' and gle.is_cancelled = 0 and gle.company = %s
				and gle.cost_center = %s and gle.posting_date between %s and %s""",
			(f.company, cost_center, f.from_date, f.to_date),
		)[0][0]
	)


def money(label, fieldname, width=110):
	return {"label": _(label), "fieldname": fieldname, "fieldtype": "Currency", "width": width}


def order_columns():
	return [
		{"label": _("Sales Order"), "fieldname": "sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 175},
		{"label": _("Date"), "fieldname": "transaction_date", "fieldtype": "Date", "width": 100},
		{"label": _("Salesman"), "fieldname": "sales_person", "fieldtype": "Link", "options": "Sales Person", "width": 120},
		{"label": _("Customer"), "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 140},
		{"label": _("Source"), "fieldname": "warehouse", "fieldtype": "Data", "width": 100},
		money("Sales", "sales"), money("Cost", "cost"), money("Gross Profit", "gross_profit"),
		{"label": _("GP %"), "fieldname": "gp_percent", "fieldtype": "Percent", "width": 80},
	]


def salesman_columns():
	return [
		{"label": _("Salesman"), "fieldname": "sales_person", "fieldtype": "Link", "options": "Sales Person", "width": 140},
		money("Sales", "sales"), money("Cost", "cost"), money("Gross Profit", "gross_profit"),
		{"label": _("GP %"), "fieldname": "gp_percent", "fieldtype": "Percent", "width": 80},
		{"label": _("Expense Cost Centre"), "fieldname": "cost_center", "fieldtype": "Link", "options": "Cost Center", "width": 160},
		money("His Expenses", "expenses"), money("Profit", "profit"),
	]
