"""Screenshots for the UAT manual. Needs the site running and the sample data + walkthrough loaded.

python docs/manual/shoot.py            (Playwright for Python, uses the installed Google Chrome)
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://a3-3a-trading.localhost:8011"
OUT = Path(__file__).parent / "img"
PWD = "Test@1234"
AW1 = "AW-0001"


def users(name):
	return f"{name}@3a.example.com"


def wait(pg, ms=1200):
	pg.wait_for_load_state("networkidle")
	pg.wait_for_timeout(ms)


def scroll_to(selector):
	def run(pg):
		# Open the form tab that holds the field, then scroll to it.
		pg.evaluate(
			"""sel => { const pane = document.querySelector(sel)?.closest('.tab-pane');
			if (pane) document.getElementById(`${pane.id}-tab`)?.click(); }""",
			selector,
		)
		wait(pg, 600)
		pg.locator(selector).first.scroll_into_view_if_needed()
		pg.mouse.wheel(0, -120)
		wait(pg, 500)

	return run


def open_first_item_row(pg):
	pg.locator('[data-fieldname="items"] .grid-row[data-idx="1"] .btn-open-row').first.click()
	wait(pg, 800)
	# Net rate / net amount sit just above Valuation Rate and Gross Profit (hidden from salesmen).
	pg.locator('.grid-row-open [data-fieldname="base_net_amount"]').first.scroll_into_view_if_needed()
	pg.mouse.wheel(0, 150)
	wait(pg, 500)


def type_customer(pg):
	inp = pg.locator('.frappe-control[data-fieldname="customer"] input').first
	inp.click()
	inp.type("Cust", delay=80)
	wait(pg, 1500)


def item_series_flow(ctx):
	"""Create an item in AW through the form, move it to TR with Change Code Series, then delete it."""
	pg = ctx.new_page()
	pg.goto("/app/item/new")
	wait(pg)
	series = pg.locator('.frappe-control[data-fieldname="custom_item_code_series"] input').first
	series.click()
	wait(pg, 1000)
	pg.screenshot(path=OUT / "02-item-new.png")
	series.fill("AW")
	wait(pg, 800)
	pg.keyboard.press("Escape")
	pg.locator('.frappe-control[data-fieldname="item_name"] input').first.fill("Window Handle Silver")
	group = pg.locator('.frappe-control[data-fieldname="item_group"] input').first
	group.fill("Products")
	wait(pg, 800)
	pg.keyboard.press("Escape")
	pg.keyboard.press("Control+s")
	pg.wait_for_function("() => window.cur_frm && !cur_frm.is_new() && cur_frm.doc.name.startsWith('AW-')", timeout=20000)
	wait(pg, 1500)
	code = pg.evaluate("cur_frm.doc.name")
	assert code == "AW-0004", code
	pg.screenshot(path=OUT / "02b-item-saved.png")
	pg.get_by_role("button", name="Change Code Series").click()
	wait(pg, 800)
	inp = pg.locator('.modal.show .frappe-control[data-fieldname="series"] input').first
	inp.fill("TR")
	wait(pg, 1000)
	pg.keyboard.press("Escape")
	pg.screenshot(path=OUT / "02c-change-series.png")
	pg.locator(".modal.show").get_by_role("button", name="Change", exact=True).click()
	pg.wait_for_function("() => window.cur_frm && cur_frm.doc.name.startsWith('TR-')", timeout=20000)
	wait(pg, 1500)
	assert pg.evaluate("cur_frm.doc.name") == "TR-0002"
	pg.screenshot(path=OUT / "02d-item-moved.png")
	pg.evaluate("frappe.xcall('frappe.client.delete', {doctype: 'Item', name: 'TR-0002'})")
	wait(pg, 1500)
	pg.close()
	print("shot item series flow")


def generate_prepared_report(pg):
	# Stock Balance is a background report: ask for it, let the worker build it, reload.
	pg.get_by_role("button", name="Generate New Report").click()
	pg.wait_for_timeout(8000)
	pg.reload()
	wait(pg, 2500)


def click_view_salesman(pg):
	pg.locator('.frappe-control[data-fieldname="group_by"] select').first.select_option("Salesman")
	wait(pg, 1800)


# (user, file, url, prepare)
SHOTS = [
	# Setup, as head office
	("manager", "01-item-code-series", "/app/item-code-series", None),
	("manager", "02-item-flow", None, item_series_flow),
	("manager", "04-warehouses", "/app/warehouse/view/tree", None),
	("manager", "05-cost-centres", "/app/cost-center/view/tree", None),
	("manager", "06-employee", "/app/employee/HR-EMP-00001", None),
	("manager", "07-customer-sales-team", "/app/customer/Customer D", scroll_to('[data-fieldname="sales_team"]')),
	("manager", "08-sales-person-tree", "/app/sales-person/view/tree", None),
	# Salesman access
	("salesman1", "10-s1-customers", "/app/customer", None),
	("salesman2", "11-s2-customers", "/app/customer", None),
	("salesman1", "12-s1-new-order-customer", "/app/sales-order/new", type_customer),
	("salesman1", "13-s1-order-route-b", "/app/sales-order/SAL-ORD-2026-00002", None),
	("salesman1", "14-s1-order-row-no-cost", "/app/sales-order/SAL-ORD-2026-00002", open_first_item_row),
	("manager", "15-mgr-order-row-cost", "/app/sales-order/SAL-ORD-2026-00002", open_first_item_row),
	("salesman1", "16-s1-other-order-denied", "/app/sales-order/SAL-ORD-2026-00003", None),
	("salesman1", "17-s1-invoices", "/app/sales-invoice", None),
	("salesman1", "18-s1-journal-denied", "/app/journal-entry", None),
	("salesman1", "19-s1-stock-price-report", "/app/query-report/Stock and Selling Price", None),
	("salesman1", "20-s1-quotation", "/app/quotation/SAL-QTN-2026-00001", None),
	# Route A and B deliveries
	("warehouse.dammam", "21-dn-route-b", "/app/delivery-note/MAT-DN-2026-00001", None),
	("warehouse.jeddah", "22-dn-route-a", "/app/delivery-note/MAT-DN-2026-00002", None),
	("manager", "23-invoice", "/app/sales-invoice/ACC-SINV-2026-00001", None),
	# Route C
	("warehouse.jeddah", "30-material-request", "/app/material-request/MAT-MR-2026-00001", None),
	("warehouse.dammam", "31-stock-entry-send", "/app/stock-entry/MAT-STE-2026-00001", None),
	("warehouse.jeddah", "32-stock-entry-receive", "/app/stock-entry/MAT-STE-2026-00002", scroll_to('[data-fieldname="additional_costs"]')),
	("manager", "33-stock-ledger", f"/app/query-report/Stock Ledger?item_code={AW1}", None),
	("manager", "34-stock-balance", f"/app/query-report/Stock Balance?item_code={AW1}", generate_prepared_report),
	# Expenses and reports
	("manager", "40-expense-journal", "/app/journal-entry/ACC-JV-2026-00001", scroll_to('[data-fieldname="accounts"]')),
	("manager", "41-salesman-profit-orders", "/app/query-report/Salesman Profit", None),
	("manager", "42-salesman-profit-salesman", "/app/query-report/Salesman Profit", click_view_salesman),
	("manager", "43-gross-profit-sales-person", "/app/query-report/Gross Profit?group_by=Sales Person", None),
	("manager", "44-profitability-analysis", "/app/query-report/Profitability Analysis?based_on=Cost Center", None),
	("manager", "45-profit-and-loss", "/app/query-report/Profit and Loss Statement", None),
]


def main(only=None):
	OUT.mkdir(exist_ok=True)
	with sync_playwright() as p:
		browser = p.chromium.launch(channel="chrome")
		contexts = {}
		for user, name, url, prepare in SHOTS:
			if only and not any(o in name for o in only):
				continue
			if user not in contexts:
				ctx = browser.new_context(viewport={"width": 1440, "height": 900}, base_url=BASE)
				r = ctx.request.post("/api/method/login", data={"usr": users(user), "pwd": PWD})
				assert r.ok, (user, r.status)
				contexts[user] = ctx
			if url is None:
				prepare(contexts[user])
				continue
			pg = contexts[user].new_page()
			pg.goto(url)
			wait(pg)
			if prepare:
				prepare(pg)
			pg.screenshot(path=OUT / f"{name}.png")
			pg.close()
			print("shot", name)
		browser.close()


if __name__ == "__main__":
	import sys

	main(sys.argv[1:])
