"""Install/migrate hooks. Sample data loads only where site config has "a3_load_sample_data": 1 (UAT sites)."""

import frappe

from a3_3a_trading.setup import configure, demo


def after_install():
	# Patches are marked done on install, so the setup runs here for fresh installs.
	configure.run()
	load_sample_data_if_enabled()


def after_migrate():
	load_sample_data_if_enabled()


def load_sample_data_if_enabled():
	if frappe.conf.get("a3_load_sample_data"):
		demo.run()  # idempotent: skips what already exists
