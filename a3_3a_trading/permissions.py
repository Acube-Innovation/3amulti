"""Salesman access rule: a 3A Salesman sees only customers whose Sales Team holds his
Sales Person (Sales Person -> Employee -> User), and only those customers' documents."""

import frappe

SALESMAN_ROLE = "3A Salesman"
# Anyone holding one of these sees everything, even if also a salesman.
UNRESTRICTED_ROLES = {"System Manager", "Sales Manager", "Accounts User", "Accounts Manager", "Stock User"}
CUSTOMER_FIELD = {"Customer": "name", "Quotation": "party_name", "Sales Order": "customer", "Sales Invoice": "customer"}


def is_restricted(user):
	if user == "Administrator":
		return False
	roles = set(frappe.get_roles(user))
	return SALESMAN_ROLE in roles and not roles & UNRESTRICTED_ROLES


def _customers_sql(user):
	return f"""select st.parent from `tabSales Team` st
		join `tabSales Person` sp on sp.name = st.sales_person
		join `tabEmployee` e on e.name = sp.employee
		where st.parenttype = 'Customer' and e.user_id = {frappe.db.escape(user)}"""


def query_conditions(user=None, doctype=None):
	user = user or frappe.session.user
	if not is_restricted(user):
		return ""
	cond = f"`tab{doctype}`.`{CUSTOMER_FIELD[doctype]}` in ({_customers_sql(user)})"
	if doctype == "Quotation":
		cond = f"(`tabQuotation`.quotation_to = 'Customer' and {cond})"
	return cond


def has_permission(doc, ptype=None, user=None, debug=False):
	user = user or frappe.session.user
	if not is_restricted(user):
		return True
	customer = doc.get(CUSTOMER_FIELD[doc.doctype])
	if not customer and doc.is_new():
		return True  # a blank new document; the customer is checked once it is chosen
	if doc.doctype == "Quotation" and doc.quotation_to != "Customer":
		return False
	return bool(frappe.db.sql(f"select 1 from ({_customers_sql(user)}) c where c.parent = %s", customer))
