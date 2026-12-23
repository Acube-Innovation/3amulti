"""Install/migrate hooks. Sample data loads only where site config has "a3_load_sample_data": 1 (UAT sites)."""

import frappe

from a3_3a_trading.setup import configure, demo


def after_install():
	# Patches are marked done on install, so the setup runs here for fresh installs.
	configure.run()
	load_sample_data_if_enabled()


def after_migrate():
	# Catches sites where the app was installed before this hook existed (setup never ran).
	if not frappe.db.exists("Custom Field", "Item-custom_item_code_series"):
		configure.run()
	load_sample_data_if_enabled()


def load_sample_data_if_enabled():
	if frappe.conf.get("a3_load_sample_data"):
		demo.run()  # idempotent: skips what already exists


@frappe.whitelist()
def load_sample_data():
	"""UAT sites where site config can't be edited: run from the desk browser console as Administrator."""
	frappe.only_for("System Manager")
	demo.run()
	return "3A sample data loaded"
