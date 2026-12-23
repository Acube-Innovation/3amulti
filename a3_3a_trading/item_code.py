"""Item code from an Item Code Series: PREFIX-0001, filling the lowest free number first."""

import frappe
from frappe import _


def next_code(prefix, digits):
	"""Lowest free PREFIX-NNNN. Gaps left by deleted items or series changes are reused."""
	start = len(prefix) + 1
	used = set()
	for name in frappe.get_all("Item", filters={"name": ["like", f"{prefix}-%"]}, pluck="name"):
		number = name[start:]
		if len(number) == digits and number.isdigit():
			used.add(int(number))
	n = 1
	while n in used:
		n += 1
	if len(str(n)) > digits:
		frappe.throw(_("Item Code Series {0} is full").format(prefix))
	return f"{prefix}-{n:0{digits}d}"


def _lock_and_next(series):
	# Row lock until commit, so two users saving at once cannot get the same code.
	row = frappe.db.sql("select prefix, digits from `tabItem Code Series` where name = %s for update", series, as_dict=1)
	if not row:
		frappe.throw(_("Item Code Series {0} not found").format(series))
	return next_code(row[0].prefix, row[0].digits)


def refresh(series):
	if series and frappe.db.exists("Item Code Series", series):
		prefix, digits = frappe.db.get_value("Item Code Series", series, ["prefix", "digits"])
		frappe.db.set_value("Item Code Series", series, "next_code", next_code(prefix, digits), update_modified=False)


def before_insert(doc, method=None):
	if doc.get("custom_item_code_series") and not doc.variant_of:
		doc.item_code = _lock_and_next(doc.custom_item_code_series)


def after_insert(doc, method=None):
	refresh(doc.get("custom_item_code_series"))


def after_delete(doc, method=None):
	refresh(doc.get("custom_item_code_series"))


@frappe.whitelist()
def change_series(item_code: str, series: str) -> str:
	"""Move an item to another series: it gets that series' next free code, and its old number
	becomes free for the next new item of the old series. Renames the item everywhere."""
	old_series = frappe.db.get_value("Item", item_code, "custom_item_code_series")
	if series == old_series:
		frappe.throw(_("The item is already in series {0}").format(series))
	frappe.has_permission("Item", "write", doc=item_code, throw=True)
	new_code = _lock_and_next(series)
	frappe.db.set_value("Item", item_code, "custom_item_code_series", series)
	new_name = frappe.rename_doc("Item", item_code, new_code)
	refresh(old_series)
	refresh(series)
	return new_name
