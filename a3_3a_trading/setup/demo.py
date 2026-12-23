"""Sample data for testing only. Never run on production. Safe to run again.

bench --site <site> execute a3_3a_trading.setup.demo.run
"""

import frappe
from frappe.utils import add_days, getdate, nowdate

from a3_3a_trading.setup import configure
from a3_3a_trading.setup.configure import ABBR, COMPANY, SALESMAN

PASSWORD = "Test@1234"
DOMAIN = "3a.example.com"

SERIES = {"AW": "Aluminium window parts", "TR": "Tracks and rails", "NP": "Packing"}

# (series, item name, description, selling price, {warehouse: (qty, rate)})
# AW-0001 is used in the sample walkthrough, AW-0002 starts identical so testers get the same figures.
ITEMS = [
	("AW", "Window Frame 120x100", "Aluminium window frame 120 x 100 cm", 100, {"Dammam": (100, 80), "Jeddah": (20, 90)}),
	("AW", "Window Frame 120x100 Bronze", "Aluminium window frame 120 x 100 cm, bronze", 100, {"Dammam": (100, 80), "Jeddah": (20, 90)}),
	("AW", "Sliding Track 3m", "Aluminium sliding track 3 m", 60, {"Dammam": (200, 45), "Riyadh": (50, 48)}),
	("TR", "Carton Box Large", "Carton box, large", 15, {"Dammam": (500, 9), "Jeddah": (100, 10), "Riyadh": (100, 10)}),
	("NP", "Carton Box Small", "Carton box, small", 8, {"Dammam": (800, 4), "Riyadh": (200, 5)}),
]

# (user id, full name, warehouse team or None, roles)
USERS = [
	("salesman1", "Salesman 1", "Jeddah", [SALESMAN]),
	("salesman2", "Salesman 2", "Jeddah", [SALESMAN]),
	("salesman3", "Salesman 3", "Dammam", [SALESMAN]),
	("warehouse.dammam", "Dammam Warehouse", None, ["Stock User"]),
	("warehouse.jeddah", "Jeddah Warehouse", None, ["Stock User"]),
	("manager", "Head Office Manager", None, [
		"Sales Manager", "Sales User", "Accounts Manager", "Accounts User",
		"Stock Manager", "Stock User", "Item Manager", "Purchase Manager", "Purchase User", "HR User",
	]),
]

# customer: [(salesman, share %)]
CUSTOMERS = {
	"Customer A": [("Salesman 1", 100)],
	"Customer B": [("Salesman 1", 100)],
	"Customer C": [("Salesman 2", 100)],
	"Customer D": [("Salesman 1", 50), ("Salesman 3", 50)],
}

# salesman: (expense account, amount) booked to his own cost centre
EXPENSES = {"Salesman 1": ("Travel Expenses", 120), "Salesman 2": ("Telephone Expenses", 60)}


def run():
	frappe.set_user("Administrator")
	configure.fiscal_year()  # opening stock is dated 1 Jan
	item_series()
	items = make_items()
	opening_stock(items)
	people()
	customers()
	expenses()
	frappe.db.commit()
	print("3A sample data done")
	for code, name in items:
		print(f"  {code}  {name}")


def item_series():
	for prefix, desc in SERIES.items():
		if not frappe.db.exists("Item Code Series", prefix):
			frappe.get_doc({"doctype": "Item Code Series", "prefix": prefix, "digits": 4, "description": desc}).insert()


def make_items():
	out = []
	for prefix, item_name, desc, price, _stock in ITEMS:
		code = frappe.db.get_value("Item", {"item_name": item_name}, "name")
		if not code:
			item = frappe.get_doc(
				{
					"doctype": "Item",
					"custom_item_code_series": prefix,
					"item_name": item_name,
					"description": desc,
					"item_group": "Products",
					"stock_uom": "Nos",
					"is_stock_item": 1,
					"include_item_in_manufacturing": 0,
				}
			).insert()
			code = item.name
		if not frappe.db.exists("Item Price", {"item_code": code, "price_list": "Standard Selling"}):
			frappe.get_doc(
				{"doctype": "Item Price", "item_code": code, "price_list": "Standard Selling", "price_list_rate": price}
			).insert()
		out.append((code, frappe.db.get_value("Item", code, "item_name")))
	return out


def opening_stock(items):
	if frappe.db.exists("Stock Reconciliation", {"purpose": "Opening Stock", "docstatus": 1, "company": COMPANY}):
		return
	rows = []
	for (code, _name), (_p, _n, _d, _price, stock) in zip(items, ITEMS):
		for wh, (qty, rate) in stock.items():
			rows.append({"item_code": code, "warehouse": f"{wh} - {ABBR}", "qty": qty, "valuation_rate": rate})
	sr = frappe.get_doc(
		{
			"doctype": "Stock Reconciliation",
			"company": COMPANY,
			"purpose": "Opening Stock",
			"posting_date": f"{getdate().year}-01-01",
			"set_posting_time": 1,
			"expense_account": f"Temporary Opening - {ABBR}",
			"items": rows,
		}
	)
	sr.insert()
	sr.submit()


def people():
	for uid, full_name, team, roles in USERS:
		email = f"{uid}@{DOMAIN}"
		if not frappe.db.exists("User", email):
			first, _, last = full_name.partition(" ")
			user = frappe.get_doc(
				{"doctype": "User", "email": email, "first_name": first, "last_name": last, "send_welcome_email": 0, "new_password": PASSWORD}
			).insert()
			user.add_roles(*roles)
		if not team:
			continue

		cost_center = f"{full_name} - {ABBR}"
		if not frappe.db.exists("Cost Center", cost_center):
			frappe.get_doc(
				{"doctype": "Cost Center", "cost_center_name": full_name, "parent_cost_center": f"Employees - {ABBR}", "company": COMPANY}
			).insert()

		employee = frappe.db.get_value("Employee", {"user_id": email})
		if not employee:
			first, _, last = full_name.partition(" ")
			employee = frappe.get_doc(
				{
					"doctype": "Employee",
					"first_name": first,
					"last_name": last,
					"company": COMPANY,
					"gender": "Male",
					"date_of_birth": "1990-01-01",
					"date_of_joining": f"{getdate().year}-01-01",
					"user_id": email,
					"custom_cost_center": cost_center,
				}
			).insert().name

		if not frappe.db.exists("Sales Person", full_name):
			frappe.get_doc(
				{"doctype": "Sales Person", "sales_person_name": full_name, "parent_sales_person": f"{team} Team", "employee": employee}
			).insert()


def customers():
	for name, team in CUSTOMERS.items():
		if frappe.db.exists("Customer", name):
			continue
		frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": name,
				"customer_type": "Company",
				"customer_group": "Commercial",
				"territory": "Saudi Arabia",
				"sales_team": [{"sales_person": sp, "allocated_percentage": pct} for sp, pct in team],
			}
		).insert()


def expenses():
	for sp, (account, amount) in EXPENSES.items():
		remark = f"Sample expense for {sp}"
		if frappe.db.exists("Journal Entry", {"user_remark": remark, "docstatus": 1}):
			continue
		cost_center = f"{sp} - {ABBR}"
		je = frappe.get_doc(
			{
				"doctype": "Journal Entry",
				"company": COMPANY,
				"posting_date": add_days(nowdate(), -1),
				"user_remark": remark,
				"accounts": [
					{"account": f"{account} - {ABBR}", "debit_in_account_currency": amount, "cost_center": cost_center},
					{"account": f"Cash - {ABBR}", "credit_in_account_currency": amount, "cost_center": f"Main - {ABBR}"},
				],
			}
		)
		je.insert()
		je.submit()
