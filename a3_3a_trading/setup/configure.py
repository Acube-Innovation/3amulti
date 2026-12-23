"""Standard configuration for 3A Multicompany. Safe to run again.

bench --site <site> execute a3_3a_trading.setup.configure.run
"""

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.custom.doctype.property_setter.property_setter import make_property_setter
from frappe.permissions import setup_custom_perms

COMPANY = "3A Multicompany For Trading"
ABBR = "3A"
WAREHOUSES = ["Dammam", "Jeddah", "Riyadh"]
DEFAULT_WAREHOUSE = f"Dammam - {ABBR}"
SALESMAN = "3A Salesman"

# Fields that carry purchase price, cost or profit: raised to permlevel 1, which salesmen do not get.
COST_FIELDS = {
	"Item": ["valuation_rate", "last_purchase_rate"],
	"Quotation Item": ["valuation_rate", "gross_profit"],
	"Sales Order Item": ["valuation_rate", "gross_profit"],
	"Sales Invoice Item": ["incoming_rate"],
	"Delivery Note Item": ["incoming_rate"],
}
# Parent doctype whose permlevel-1 rules govern each child table above.
PARENT = {
	"Item": "Item",
	"Quotation Item": "Quotation",
	"Sales Order Item": "Sales Order",
	"Sales Invoice Item": "Sales Invoice",
	"Delivery Note Item": "Delivery Note",
}

# What a salesman may do. Everything not listed: no access.
SALESMAN_PERMS = {
	"Quotation": dict(read=1, create=1, write=1, submit=1, print=1, email=1, report=1),
	"Sales Order": dict(read=1, create=1, write=1, submit=1, print=1, email=1, report=1),
	"Sales Invoice": dict(read=1, print=1, report=1),
	"Customer": dict(read=1, report=1),
	"Item": dict(read=1, report=1),
	# No Item Price: it holds buying prices too. Selling prices are filled in server-side.
	"Price List": dict(select=1),
	"Warehouse": dict(read=1),
	"Sales Person": dict(read=1),
	"Address": dict(read=1),
	"Contact": dict(read=1),
	"Item Group": dict(read=1),
	"Brand": dict(read=1),
	"UOM": dict(read=1),
	"Territory": dict(read=1),
	"Customer Group": dict(read=1),
	"Company": dict(select=1),
	"Currency": dict(select=1),
	"Cost Center": dict(select=1),
	"Project": dict(select=1),
	"Account": dict(select=1),
	"Sales Taxes and Charges Template": dict(read=1),
	"Payment Terms Template": dict(read=1),
	"Terms and Conditions": dict(read=1),
	"Shipping Rule": dict(select=1),
}


def run():
	setup_wizard()
	fiscal_year()
	stock_settings()
	warehouses()
	company_defaults()
	cost_centers()
	custom_fields()
	salesman_role()
	hide_cost_fields()
	sales_person_tree()
	# The report builds its own total (GP % recomputed); Frappe keeps this flag across re-imports.
	frappe.db.set_value("Report", "Salesman Profit", "add_total_row", 0)
	frappe.db.commit()
	frappe.clear_cache()
	print("3A configuration done")


def setup_wizard():
	if frappe.is_setup_complete():
		ensure_company()
		return
	from frappe.desk.page.setup_wizard.setup_wizard import setup_complete

	year = frappe.utils.getdate().year
	result = setup_complete(
		{
			"language": "English",
			"country": "Saudi Arabia",
			"timezone": "Asia/Riyadh",
			"currency": "SAR",
			"full_name": "3A Admin",
			"email": "admin@3a.example.com",
			"password": "Test@1234",
			"company_name": COMPANY,
			"company_abbr": ABBR,
			"chart_of_accounts": "Standard",
			"fy_start_date": f"{year}-01-01",
			"fy_end_date": f"{year}-12-31",
			"setup_demo": 0,
		}
	)
	frappe.db.commit()
	if not frappe.is_setup_complete():
		frappe.throw(f"Setup wizard failed: {result}")


def ensure_company():
	"""Wizard already done (e.g. on Frappe Cloud) with another company: add 3A's own."""
	abbr = frappe.db.get_value("Company", COMPANY, "abbr")
	if abbr and abbr != ABBR:
		frappe.throw(f"Company {COMPANY} exists with abbreviation {abbr}; 3A setup expects {ABBR}.")
	if not abbr:
		# Insert also creates the chart of accounts, default warehouses (incl. Goods In Transit) and Main cost centre.
		frappe.get_doc(
			{
				"doctype": "Company",
				"company_name": COMPANY,
				"abbr": ABBR,
				"country": "Saudi Arabia",
				"default_currency": "SAR",
				"create_chart_of_accounts_based_on": "Standard Template",
				"chart_of_accounts": "Standard",
			}
		).insert()


def fiscal_year():
	"""Calendar-year FY for 3A if none covers it (e.g. the wizard was run for another company)."""
	from erpnext.accounts.utils import FiscalYearError, get_fiscal_year

	year = frappe.utils.getdate().year
	try:
		get_fiscal_year(f"{year}-01-01", company=COMPANY)
	except FiscalYearError:
		frappe.get_doc(
			{
				"doctype": "Fiscal Year",
				"year": f"{year} ({ABBR})",
				"year_start_date": f"{year}-01-01",
				"year_end_date": f"{year}-12-31",
				"companies": [{"company": COMPANY}],
			}
		).insert()


def stock_settings():
	ss = frappe.get_single("Stock Settings")
	# Valuation method can only change before the first stock transaction.
	if not frappe.db.exists("Stock Ledger Entry"):
		ss.valuation_method = "Moving Average"
	# Item code comes from the chosen Item Code Series (a3_3a_trading.item_code), not a naming series.
	ss.item_naming_by = "Item Code"
	ss.save()


def warehouses():
	parent = f"All Warehouses - {ABBR}"
	for wh in WAREHOUSES:
		if not frappe.db.exists("Warehouse", f"{wh} - {ABBR}"):
			frappe.get_doc(
				{"doctype": "Warehouse", "warehouse_name": wh, "company": COMPANY, "parent_warehouse": parent}
			).insert()
	frappe.db.set_single_value("Stock Settings", "default_warehouse", DEFAULT_WAREHOUSE)
	# The wizard's generic warehouses are not used by 3A.
	for wh in ("Stores", "Work In Progress", "Finished Goods"):
		name = f"{wh} - {ABBR}"
		if frappe.db.exists("Warehouse", name):
			frappe.db.set_value("Warehouse", name, "disabled", 1)


def company_defaults():
	c = frappe.get_doc("Company", COMPANY)
	c.default_in_transit_warehouse = f"Goods In Transit - {ABBR}"
	c.cost_center = f"Main - {ABBR}"
	if not frappe.db.exists("Stock Ledger Entry", {"company": COMPANY}):
		c.valuation_method = "Moving Average"
	c.save()
	frappe.db.set_single_value("Selling Settings", "selling_price_list", "Standard Selling")
	for key, value in {"company": COMPANY, "currency": "SAR", "country": "Saudi Arabia"}.items():
		frappe.db.set_default(key, value)


def cost_centers():
	if not frappe.db.exists("Cost Center", f"Employees - {ABBR}"):
		frappe.get_doc(
			{
				"doctype": "Cost Center",
				"cost_center_name": "Employees",
				"parent_cost_center": f"{COMPANY} - {ABBR}",
				"company": COMPANY,
				"is_group": 1,
			}
		).insert()


def custom_fields():
	# Replaced by Item Code Series (item code, not item name, now comes from the series).
	if frappe.db.exists("Custom Field", "Item-custom_item_name_series"):
		frappe.delete_doc("Custom Field", "Item-custom_item_name_series", force=True)
	if frappe.db.exists("DocType", "Item Name Series"):
		frappe.delete_doc("DocType", "Item Name Series", force=True)
	make_property_setter("Item", "item_code", "reqd", 0, "Check")
	make_property_setter("Item", "item_code", "read_only", 1, "Check")
	make_property_setter("Item", "item_name", "reqd", 1, "Check")
	create_custom_fields(
		{
			"Item": [
				{
					"fieldname": "custom_item_code_series",
					"label": "Item Code Series",
					"fieldtype": "Link",
					"options": "Item Code Series",
					"insert_after": "naming_series",
					"reqd": 1,
					"set_only_once": 1,
					"in_standard_filter": 1,
					"description": "Pick a series (e.g. AW); the item code is given as its next free number, AW-0001. To move the item later use Change Code Series.",
				}
			],
			"Employee": [
				{
					"fieldname": "custom_cost_center",
					"label": "Expense Cost Center",
					"fieldtype": "Link",
					"options": "Cost Center",
					"insert_after": "company",
					"description": "This person's own expenses (fuel, phone, travel) are booked here.",
				}
			],
		}
	)


def set_perm(doctype, role, permlevel=0, **flags):
	"""Get or create a Custom DocPerm row and set the given flags on it."""
	setup_custom_perms(doctype)
	name = frappe.db.get_value(
		"Custom DocPerm", {"parent": doctype, "role": role, "permlevel": permlevel, "if_owner": 0}
	)
	doc = frappe.get_doc("Custom DocPerm", name) if name else frappe.new_doc("Custom DocPerm")
	doc.update({"parent": doctype, "parenttype": "DocType", "parentfield": "permissions", "role": role, "permlevel": permlevel})
	doc.update(flags)
	doc.save(ignore_permissions=True)


def salesman_role():
	if not frappe.db.exists("Role", SALESMAN):
		frappe.get_doc({"doctype": "Role", "role_name": SALESMAN, "desk_access": 1}).insert()
	for doctype, flags in SALESMAN_PERMS.items():
		set_perm(doctype, SALESMAN, **flags)
	# Warehouse team (Stock User) sees the orders it has to supply.
	set_perm("Sales Order", "Stock User", read=1, report=1, print=1)
	set_perm("Customer", "Stock User", read=1)


def hide_cost_fields():
	for doctype, fields in COST_FIELDS.items():
		for field in fields:
			make_property_setter(doctype, field, "permlevel", 1, "Int")
	for parent in set(PARENT.values()):
		setup_custom_perms(parent)
		for p in frappe.get_all(
			"Custom DocPerm", filters={"parent": parent, "permlevel": 0, "read": 1}, fields=["role", "write"]
		):
			if p.role not in (SALESMAN, "All", "Guest", "Desk User"):
				set_perm(parent, p.role, 1, read=1, write=p.write)


def sales_person_tree():
	for wh in WAREHOUSES:
		team = f"{wh} Team"
		if not frappe.db.exists("Sales Person", team):
			frappe.get_doc(
				{"doctype": "Sales Person", "sales_person_name": team, "parent_sales_person": "Sales Team", "is_group": 1}
			).insert()
