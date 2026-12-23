"""Builds docs/3A-ERPNext-Implementation-Summary.html (throwaway generator)."""

from html import escape

OUT = "/home/acube/Projects/a3-3a-trading/docs/3A-ERPNext-Implementation-Summary.html"

C = {  # fill, stroke
	"std": ("#ffffff", "#9aa6bd"),
	"cus": ("#14213d", "#14213d"),
	"D": ("#e0f1ef", "#0b6e69"),
	"J": ("#fcebdf", "#b4500f"),
	"R": ("#eae8f8", "#4b3fa7"),
	"soft": ("#f3f5f9", "#9aa6bd"),
}


def box(x, y, w, h, title, sub="", kind="std"):
	fill, stroke = C[kind]
	ink = "#ffffff" if kind == "cus" else "#14213d"
	mut = "#c9d1e3" if kind == "cus" else "#55607a"
	out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>']
	lines = [title] if isinstance(title, str) else title
	subs = [sub] if isinstance(sub, str) and sub else (sub or [])
	total = len(lines) * 13 + len(subs) * 12
	ty = y + (h - total) / 2 + 11
	for t in lines:
		out.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="10.6" font-weight="700" fill="{ink}">{escape(t)}</text>')
		ty += 13
	for t in subs:
		out.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="9.2" fill="{mut}">{escape(t)}</text>')
		ty += 12
	return "".join(out)


def arrow(x1, y1, x2, y2, label="", dash=False):
	d = ' stroke-dasharray="4 3"' if dash else ""
	s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#55607a" stroke-width="1.3" marker-end="url(#ah)"{d}/>'
	if label:
		s += f'<text x="{(x1 + x2) / 2 + 4}" y="{(y1 + y2) / 2 - 4}" font-size="9.5" fill="#55607a">{escape(label)}</text>'
	return s


def path(points, label="", lx=0, ly=0):
	pts = " ".join(f"{x},{y}" for x, y in points)
	s = f'<polyline points="{pts}" fill="none" stroke="#55607a" stroke-width="1.3" marker-end="url(#ah)"/>'
	if label:
		s += f'<text x="{lx}" y="{ly}" font-size="9.5" fill="#55607a">{escape(label)}</text>'
	return s


def svg(h, body):
	return (
		f'<svg viewBox="0 0 720 {h}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Noto Sans, Arial, sans-serif">'
		'<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
		'<path d="M0,0 L10,5 L0,10 z" fill="#55607a"/></marker></defs>' + body + "</svg>"
	)


def chain(y, items, h=52, w=None, gap=18, x0=0):
	n = len(items)
	w = w or (720 - x0 - gap * (n - 1)) / n
	out = []
	for i, it in enumerate(items):
		x = x0 + i * (w + gap)
		out.append(box(x, y, w, h, *it))
		if i:
			out.append(arrow(x - gap, y + h / 2, x - 1, y + h / 2))
	return "".join(out)


def lane_label(y, text, color="#14213d"):
	return f'<text x="0" y="{y}" font-size="10.5" font-weight="700" fill="{color}">{escape(text)}</text>'


# ---------- Diagrams ----------

d_item = svg(248, "".join([
	lane_label(12, "New item"),
	chain(20, [
		(["Pick series"], "e.g. AW", "std"),
		(["Type item name"], ["item code field", "is hidden"], "std"),
		(["Save"], "", "std"),
		(["before_insert"], ["locks series,", "lowest free no."], "cus"),
		(["Item AW-0010"], "name = item_code", "std"),
		(["after_insert"], ["refreshes", "Next Item Code"], "cus"),
	], h=56),
	lane_label(112, "Change series (button on Item)"),
	chain(120, [
		(["Item AW-0008"], "open in form", "std"),
		(["Change Code", "Series button"], "choose NP", "cus"),
		(["change_series()"], ["locks NP, lowest", "free: NP-0003"], "cus"),
		(["rename_doc"], ["renames item in", "all documents"], "std"),
		(["Refresh"], "AW and NP next codes", "cus"),
		(["AW-0008 is free"], ["next new AW item", "gets AW-0008"], "soft"),
	], h=56),
	f'<text x="0" y="208" font-size="9.8" fill="#55607a">Lowest free number = scan Item names LIKE "AW-%" with exactly 4 digits and take the first gap from 0001.</text>',
	f'<text x="0" y="222" font-size="9.8" fill="#55607a">Deleting an item (after_delete hook) frees its number the same way.</text>',
	f'<text x="0" y="240" font-size="9.8" fill="#55607a">Dark boxes = our custom code; white = standard ERPNext / Frappe.</text>',
]))

d_access = svg(206, "".join([
	chain(10, [
		(["User"], "salesman1@…", "std"),
		(["Employee"], "user_id", "std"),
		(["Sales Person"], "employee", "std"),
		(["Customer"], "Sales Team row", "std"),
		(["Allowed customers"], "A, B, D", "cus"),
	], h=50),
	arrow(648, 60, 648, 92),
	box(330, 92, 390, 60, ["Quotation · Sales Order · Sales Invoice · Customer"],
		["filtered by customer in the allowed list", "permission_query_conditions + has_permission hooks"], "cus"),
	box(0, 92, 300, 60, ["Applies only to role 3A Salesman"],
		["skipped for System/Sales/Accounts Manager,", "Accounts User, Stock User"], "soft"),
	f'<text x="0" y="172" font-size="9.8" fill="#55607a">Lists, link-field search, reports and direct URLs all go through the same SQL subquery (permissions.py).</text>',
	f'<text x="0" y="186" font-size="9.8" fill="#55607a">Assignment is standard: the Sales Team table on Customer.</text>',
	f'<text x="0" y="200" font-size="9.8" fill="#55607a">Cost fields are hidden by permlevel 1 (Property Setters), which the 3A Salesman role does not get.</text>',
]))

d_routes = svg(232, "".join([
	box(0, 86, 120, 56, ["Customer orders"], "via Jeddah salesman", "J"),
	arrow(120, 114, 150, 114),
	box(150, 80, 150, 68, ["Stock in Jeddah?"], ["salesman checks Stock and", "Selling Price report"], "cus"),
	path([(300, 114), (320, 114), (320, 30), (420, 30)], "Yes", 326, 24),
	path([(320, 114), (420, 114)], "No, needed now", 326, 108),
	path([(320, 114), (320, 198), (420, 198)], "No, can wait", 326, 192),
	box(420, 6, 300, 50, ["Route A: sell from Jeddah"], "SO source Jeddah › DN Jeddah › SI › Payment", "J"),
	box(420, 89, 300, 50, ["Route B: Dammam supplies the customer"], ["SO source Dammam › DN Dammam › SI", "Jeddah salesman delivers"], "D"),
	box(420, 172, 300, 50, ["Route C: restock Jeddah, then Route A"], ["MR › transfer in transit ›", "End Transit + transport cost"], "soft"),
]))

d_route_b = svg(205, "".join([
	lane_label(14, "Jeddah salesman", "#b4500f"),
	lane_label(84, "Dammam warehouse", "#0b6e69"),
	lane_label(154, "Accounts"),
	'<line x1="0" y1="64" x2="720" y2="64" stroke="#d5dbe6"/><line x1="0" y1="134" x2="720" y2="134" stroke="#d5dbe6"/>',
	box(120, 18, 130, 40, ["1. Sales Order"], "Customer B · source Dammam", "J"),
	box(120, 88, 130, 40, ["2. Order received"], "checks and packs", "D"),
	box(280, 88, 140, 40, ["3. Delivery Note"], "Dammam stock out at avg 80", "D"),
	box(450, 18, 130, 40, ["4. Delivery"], "salesman takes goods", "J"),
	box(450, 158, 130, 40, ["5. Sales Invoice"], "income › Main - 3A", "std"),
	box(600, 158, 120, 40, ["6. Payment Entry"], "", "std"),
	arrow(185, 58, 185, 87),
	arrow(250, 108, 279, 108),
	path([(350, 88), (350, 38), (449, 38)]),
	arrow(515, 58, 515, 157),
	arrow(580, 178, 599, 178),
]))

d_route_c = svg(225, "".join([
	lane_label(14, "Jeddah warehouse", "#b4500f"),
	lane_label(94, "Dammam warehouse", "#0b6e69"),
	'<line x1="0" y1="74" x2="720" y2="74" stroke="#d5dbe6"/>',
	box(120, 18, 150, 48, ["1. Material Request"], "Transfer 10 from Dammam", "J"),
	box(120, 98, 150, 48, ["2. Create › Material", "Transfer (In Transit)"], "", "D"),
	box(300, 98, 170, 48, ["3. Stock Entry: send"], "Dammam › Goods In Transit @ 80", "D"),
	box(500, 18, 220, 48, ["4. End Transit (Stock Entry)"], "Transit › Jeddah + Additional Cost SAR 50", "J"),
	arrow(195, 66, 195, 97),
	arrow(270, 122, 299, 122),
	path([(470, 122), (610, 122), (610, 67)]),
	f'<text x="0" y="170" font-size="10" fill="#14213d"><tspan font-weight="700">Cost: </tspan>10 × 80 = 800, + 50 transport = 850 → 85 per unit arriving. Jeddah held 20 @ 90 = 1,800 → 30 units, 2,650 → average 88.33.</text>',
	f'<text x="0" y="188" font-size="10" fill="#b4500f"><tspan font-weight="700">Rule: </tspan>enter transport only on the End Transit entry. ERPNext copies the sending entry\'s additional costs to the receiving entry,</text>',
	f'<text x="0" y="203" font-size="10" fill="#b4500f">so entering it on both counts it twice (we saw Jeddah at 90 instead of 88.33).</text>',
	f'<text x="0" y="219" font-size="9.8" fill="#55607a">Additional cost credits "Expenses Included In Valuation - 3A"; the transporter\'s bill is booked against that account.</text>',
]))

d_report = svg(215, "".join([
	box(0, 0, 210, 40, ["Sales Order Item"], "base_net_amount, pending qty, valuation", "std"),
	box(0, 50, 210, 40, ["Sales Team on the order"], "salesman + allocation %", "std"),
	box(0, 100, 210, 40, ["Stock Ledger Entry"], "actual cost of DN / SI rows (so_detail)", "std"),
	box(0, 160, 210, 40, ["GL Entry, Expense accounts"], "on Employee's Expense Cost Center", "std"),
	box(260, 40, 200, 70, ["Salesman Profit report"], ["sales × %, cost × %", "cost = delivered actual", "+ undelivered × valuation"], "cus"),
	box(510, 20, 210, 46, ["View: Sales Order"], "order, salesman, source, sales, cost, GP, GP%", "soft"),
	box(510, 90, 210, 56, ["View: Salesman"], ["GP − his expenses = profit", "own total row (GP% recomputed)"], "soft"),
	arrow(210, 20, 259, 60), arrow(210, 70, 259, 75), arrow(210, 120, 259, 92),
	path([(210, 180), (360, 180), (360, 111)]),
	arrow(460, 65, 509, 43), arrow(460, 85, 509, 115),
]))

# ---------- Document ----------

REQ = [
	("Item code from a series (AW, TR, NP…), name typed", "Item Code Series doctype + Item hooks; lowest free number reused; Change Code Series button", "cus"),
	("Three warehouses, Dammam default", "Jeddah / Dammam / Riyadh + Goods In Transit; Stock Settings default = Dammam", "std"),
	("Single cost centre for sales, totals for Saudi", "Main - 3A is the company default; standard P&L", "std"),
	("Employee-wise cost centre for expenses", "Custom field Employee.Expense Cost Center; one CC per employee under Employees - 3A", "cus"),
	("Salesman sees only his assigned customers and their documents", "Permission hooks on Customer, Quotation, Sales Order, Sales Invoice", "cus"),
	("Salesman: create quotation / SO, view SI and returns, no accounts", "New role 3A Salesman, Custom DocPerms only", "std"),
	("All warehouse stock visible to salesman, selling price only", "Script report Stock and Selling Price; Item Price not readable by salesman", "cus"),
	("Hide purchase price / cost / GP from salesman", "permlevel 1 on cost fields (Property Setters)", "std"),
	("Supply from Dammam on a Jeddah salesman's order", "Standard: SO source warehouse = Dammam, DN from Dammam", "std"),
	("Source warehouse average cost auto-filled", "Standard: Moving Average per warehouse, SO valuation_rate from Bin", "std"),
	("Transport on transfer added to valuation at target", "Standard: Stock Entry Additional Costs on End Transit entry", "std"),
	("Salesman-wise GP and profit per sales order", "Script report Salesman Profit (GP less salesman's expenses)", "cus"),
]

CUSTOM = [
	("Item Code Series (DocType)", "doctype/item_code_series/", "Prefix, digits, Next Item Code. Validates prefix A–Z/0–9."),
	("Item code logic", "item_code.py · hooks doc_events", "before_insert sets item_code (row lock); after_insert/after_delete refresh next code; whitelisted change_series() renames the item."),
	("Change Code Series button", "public/js/item.js · doctype_js", "Button + dialog on saved items; hides Item Code on new items."),
	("Custom field Item.custom_item_code_series", "setup/configure.py", "Link, mandatory, set once. Property Setters: item_code read-only / not mandatory, item_name mandatory."),
	("Custom field Employee.custom_cost_center", "setup/configure.py", "Expense Cost Center per employee, read by Salesman Profit."),
	("Salesman access rule", "permissions.py · hooks", "permission_query_conditions + has_permission for Customer, Quotation, Sales Order, Sales Invoice."),
	("Stock and Selling Price report", "report/stock_and_selling_price/", "Bin qty per warehouse + selling Item Price. Roles: 3A Salesman, stock and managers."),
	("Salesman Profit report", "report/salesman_profit/", "Per order or per salesman; actual cost from Stock Ledger; expenses from GL. Managers only."),
]

STD = [
	"Company <b>3A Multicompany For Trading</b> (abbr 3A), Saudi Arabia, SAR, standard chart of accounts, FY Jan–Dec (setup wizard run from script).",
	"Valuation method <b>Moving Average</b> (Company and Stock Settings) — set before the first stock transaction.",
	"Warehouses Jeddah, Dammam, Riyadh, Goods In Transit (company default in-transit). Wizard's Stores / WIP / Finished Goods disabled.",
	"Cost centres: <b>Main - 3A</b> (default for all sales) and group <b>Employees - 3A</b> with one child per employee.",
	"Sales Person tree: Jeddah Team, Dammam Team, Riyadh Team; each salesman linked to his Employee and User.",
	"Selling Settings default price list <b>Standard Selling</b>. Stock Settings item naming by <b>Item Code</b>.",
	"Role <b>3A Salesman</b> with Custom DocPerms: Quotation / Sales Order read-create-write-submit (no cancel, amend); Customer and Sales Invoice read; masters read/select; nothing in accounts or stock documents; no Item Price.",
	"Stock User additionally reads Sales Order and Customer (warehouse team sees orders to supply).",
	"Cost fields at permlevel 1: Item valuation_rate, last_purchase_rate; Quotation/SO Item valuation_rate, gross_profit; SI/DN Item incoming_rate. Level-1 read given to every role that already reads the parent, except 3A Salesman.",
]

PERM = [
	("Customers", "Assigned only, view", "All (view)", "All"),
	("Quotation, Sales Order", "Own customers: create, edit draft, submit", "SO: view", "All"),
	("Sales Invoice, returns", "Own customers: view", "–", "All"),
	("Delivery Note, Material Request, Stock Entry", "–", "Create, submit", "All"),
	("Payments, Journal Entries, ledgers", "–", "–", "Yes"),
	("Stock qty all warehouses + selling price", "Report only", "Yes", "Yes"),
	("Valuation, purchase price, gross profit", "Hidden", "Visible (to confirm with 3A)", "Yes"),
]

CHECKS = [
	("Item codes", "AW-0001…, TR-0001, NP-0001; new AW → AW-0004; AW-0004 moved to NP → NP-0002; next AW reuses AW-0004; deletes free numbers"),
	("Customer visibility", "salesman1 → A, B, D · salesman2 → C · salesman3 → D"),
	("Order privacy", "salesman1 cannot read Salesman 2's SO, cannot create SO for Customer C, cannot cancel own submitted SO"),
	("No accounts / cost", "no read on GL Entry, Journal Entry, Payment Entry, Delivery Note, Stock Entry, Item Price, Bin; valuation_rate and gross_profit stripped from his SO"),
	("Route B", "SO source Dammam: rate 100, valuation 80, GP 200; Dammam 100 → 90 @ 80"),
	("Route C", "Dammam 90 → 80 @ 80; Jeddah 20 @ 90 → 30 @ 88.33 after SAR 50 transport"),
	("Route A", "Jeddah delivery cost 883.33, GP 116.67"),
	("Salesman Profit", "Salesman 1: GP 316.67 − expenses 120 = 196.67 · Salesman 2: 120 − 60 = 60 · matches standard Gross Profit by Sales Person"),
]

OPEN = [
	("Deck p10 wording", "Transport must be entered on the receiving (End Transit) entry, not on the sending one. Deck pages 2, 4 and 14 still describe the old item-code scheme; update before sending."),
	("Warehouse team and cost", "Stock User currently sees valuation (deck p5 \"No, to confirm\")."),
	("Seven confirmation points (deck p15)", "Built as assumed; answers from 3A still pending."),
	("Employee expenses", "HRMS not installed → no Expense Claim. Expenses via Journal Entry / Purchase Invoice with the employee's cost centre."),
	("Number reuse", "A freed item code can later belong to another item (by request). Make sure 3A accepts this for printed labels / old documents."),
	("Item import", "Item Code Series is mandatory, so the Data Import sheet needs that column (item code left blank)."),
	("Salesman Profit", "Sales returns not deducted yet; undelivered lines use expected cost."),
	("Not in scope", "VAT templates, ZATCA e-invoicing, print formats, portal."),
	("Repository", "Custom app not yet committed to git."),
]

FILES = [
	("apps/a3_3a_trading/", "Custom app (~400 lines of app code, ~700 lines of setup and test scripts)"),
	("setup/configure.py", "All standard configuration + custom fields, roles, perms. Idempotent; this is what runs on production."),
	("setup/demo.py", "Sample data (items, stock, users, customers, expenses). Test sites only."),
	("setup/walkthrough.py", "Runs Routes A/B/C as real users and asserts every rule above. Test sites only."),
	("docs/3A-ERPNext-Solution-Overview.pdf", "Client deck (needs the updates listed above)."),
	("docs/3A-ERPNext-UAT-Manual.pdf", "Client UAT manual, 18 tests with screenshots."),
	("docs/manual/shoot.py", "Re-takes all manual screenshots (Playwright + Chrome)."),
]


def tag(kind):
	return '<span class="tag cus">Custom</span>' if kind == "cus" else '<span class="tag">Standard</span>'


html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>3A Multicompany ERPNext: implementation summary</title>
<style>
@page{{size:A4;margin:15mm 15mm 15mm 15mm}}
*{{box-sizing:border-box;margin:0;padding:0}}
html{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:"Noto Sans","Open Sans",Ubuntu,Arial,sans-serif;color:#14213d;font-size:10pt;line-height:1.45}}
h1{{font-size:21pt;line-height:1.2;letter-spacing:-.3px}}
h2{{font-size:14pt;margin:18px 0 6px;padding-top:6px;border-top:2px solid #14213d;break-after:avoid}}
h3{{font-size:11pt;margin:12px 0 4px;break-after:avoid}}
p{{margin:4px 0}}
.mut{{color:#55607a}}
table{{width:100%;border-collapse:collapse;margin:6px 0 8px}}
th{{text-align:left;font-size:8.6pt;color:#55607a;font-weight:600;padding:3px 8px 3px 0;border-bottom:1.5px solid #14213d}}
td{{padding:4px 8px 4px 0;border-bottom:1px solid #d5dbe6;vertical-align:top}}
tr{{break-inside:avoid}}
code{{font-family:"DejaVu Sans Mono",monospace;font-size:8.6pt;background:#f3f5f9;padding:0 3px;border-radius:3px}}
.tag{{display:inline-block;font-size:8.2pt;padding:0 6px;border-radius:3px;background:#f3f5f9;white-space:nowrap}}
.tag.cus{{background:#14213d;color:#fff}}
ul{{padding-left:17px}}li{{margin:3px 0}}
.fig{{margin:6px 0 10px;break-inside:avoid}}
.fig .cap{{font-size:8.8pt;color:#55607a;margin-top:2px}}
.kpi{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0}}
.kpi div{{border:1px solid #d5dbe6;border-radius:6px;padding:6px 10px}}
.kpi b{{display:block;font-size:16pt}}
.kpi span{{font-size:8.6pt;color:#55607a}}
.pb{{break-before:page}}
</style></head><body>

<div class="mut" style="font-size:9pt">Internal · Acube · 23 December 2026</div>
<h1>3A Multicompany For Trading — ERPNext implementation summary</h1>
<p class="mut">What was built on the backend after the meeting of 17 December 2026 and the client's review points, what is standard ERPNext and what is custom, how the flows work, and what is still open.</p>

<div class="kpi">
 <div><b>12 / 12</b><span>requirements built and tested</span></div>
 <div><b>8</b><span>custom pieces (1 DocType, 2 fields, 2 reports, 3 code hooks)</span></div>
 <div><b>~400</b><span>lines of app Python/JS, excluding setup and test scripts</span></div>
 <div><b>All pass</b><span>automated walkthrough checks, run as real users</span></div>
</div>

<table>
 <tr><th>Item</th><th>Value</th></tr>
 <tr><td>Environment</td><td>Local bench, site <code>a3-3a-trading.localhost</code>, Frappe 16.66 / ERPNext 16.64, MariaDB. HRMS not installed.</td></tr>
 <tr><td>Custom app</td><td><code>a3_3a_trading</code> (module “A3 3A Trading”). Backend (desk) only, no portal.</td></tr>
 <tr><td>Company</td><td>3A Multicompany For Trading, abbr <b>3A</b>, Saudi Arabia, SAR, Moving Average.</td></tr>
 <tr><td>Approach</td><td>Configure standard ERPNext first; build only what has no standard equivalent. All setup is in code, safe to re-run, so production is set up with one command.</td></tr>
</table>

<h2>1. Requirements and how each is met</h2>
<table>
 <tr><th style="width:4%">#</th><th style="width:36%">Requirement</th><th>Solution</th><th style="width:10%">Type</th></tr>
 {"".join(f'<tr><td>{i}</td><td>{escape(r)}</td><td>{escape(s)}</td><td>{tag(k)}</td></tr>' for i, (r, s, k) in enumerate(REQ, 1))}
</table>

<h2>2. Configured in standard ERPNext</h2>
<ul>{"".join(f"<li>{s}</li>" for s in STD)}</ul>

<h2 class="pb">3. What we customised</h2>
<p class="mut">Everything lives in the custom app; no ERPNext or Frappe core file is changed.</p>
<table>
 <tr><th style="width:27%">Piece</th><th style="width:27%">Where</th><th>What it does</th></tr>
 {"".join(f'<tr><td><b>{escape(a)}</b></td><td><code>{escape(b)}</code></td><td>{escape(c)}</td></tr>' for a, b, c in CUSTOM)}
</table>
<h3>Hooks registered (hooks.py)</h3>
<ul>
 <li><code>doc_events</code> Item: <code>before_insert</code>, <code>after_insert</code>, <code>after_delete</code> → <code>a3_3a_trading.item_code</code></li>
 <li><code>doctype_js</code> Item → <code>public/js/item.js</code></li>
 <li><code>permission_query_conditions</code> and <code>has_permission</code> for Customer, Quotation, Sales Order, Sales Invoice → <code>a3_3a_trading.permissions</code></li>
</ul>

<h2>4. Roles and access</h2>
<table>
 <tr><th>Information</th><th>3A Salesman</th><th>Warehouse team (Stock User)</th><th>Head office / accounts</th></tr>
 {"".join(f'<tr><td>{escape(a)}</td><td>{escape(b)}</td><td>{escape(c)}</td><td>{escape(d)}</td></tr>' for a, b, c, d in PERM)}
</table>
<div class="fig">{d_access}<div class="cap">Figure 1. Salesman access rule: who the salesman is, and which customers (and their documents) he may see.</div></div>

<h2>5. How the flows work</h2>
<h3>5.1 Item code series</h3>
<div class="fig">{d_item}<div class="cap">Figure 2. Item code from a series, change of series, and reuse of freed numbers.</div></div>

<h3>5.2 Order routes</h3>
<div class="fig">{d_routes}<div class="cap">Figure 3. The three routes for a Jeddah salesman's order. All income goes to Main - 3A; the sale and profit count for the salesman on the order's Sales Team.</div></div>

<h3>5.3 Route B in detail: Dammam supplies, Jeddah salesman delivers</h3>
<div class="fig">{d_route_b}<div class="cap">Figure 4. Stock never enters Jeddah; it leaves Dammam at Dammam's average cost against the customer's order. No stock transfer, no custom code.</div></div>

<h3 class="pb">5.4 Route C in detail: restock with transport cost</h3>
<div class="fig">{d_route_c}<div class="cap">Figure 5. Two-step transfer through Goods In Transit with the transport charge capitalised at the target warehouse.</div></div>

<h3>5.5 Salesman Profit report</h3>
<div class="fig">{d_report}<div class="cap">Figure 6. Data sources of the Salesman Profit report. A customer with two salesmen splits sales, cost and profit by the Sales Team %.</div></div>

<h2>6. How to run it</h2>
<table>
 <tr><th style="width:38%">Command</th><th>When</th></tr>
 <tr><td><code>bench --site SITE migrate</code></td><td>After installing the app: loads the DocType and reports.</td></tr>
 <tr><td><code>bench --site SITE execute a3_3a_trading.setup.configure.run</code></td><td>Production and test: company, settings, warehouses, cost centres, role, permissions, custom fields.</td></tr>
 <tr><td><code>… a3_3a_trading.setup.demo.run</code></td><td>Test sites only: sample items, stock, users (password Test@1234), customers, expenses.</td></tr>
 <tr><td><code>… a3_3a_trading.setup.walkthrough.run</code></td><td>Test sites only: runs Routes A/B/C as real users and asserts the checks below.</td></tr>
</table>
<p class="mut">All three scripts were run twice: the second run changes nothing.</p>

<h2>7. What was verified</h2>
<table>
 <tr><th style="width:22%">Check</th><th>Result</th></tr>
 {"".join(f'<tr><td><b>{escape(a)}</b></td><td>{escape(b)}</td></tr>' for a, b in CHECKS)}
</table>
<p class="mut">Also checked in a real browser (Playwright + Chrome): item created through the form gets AW-0004; Change Code Series moves it to TR-0002; salesman screens show no cost fields and refuse other salesmen's documents. These screenshots are in the UAT manual.</p>

<h2 class="pb">8. Decisions, open points and risks</h2>
<table>
 <tr><th style="width:24%">Topic</th><th>Detail</th></tr>
 {"".join(f'<tr><td><b>{escape(a)}</b></td><td>{escape(b)}</td></tr>' for a, b in OPEN)}
</table>

<h2>9. Deliverables</h2>
<table>
 <tr><th style="width:38%">Path</th><th>Content</th></tr>
 {"".join(f'<tr><td><code>{escape(a)}</code></td><td>{escape(b)}</td></tr>' for a, b in FILES)}
</table>
</body></html>
"""

open(OUT, "w").write(html)
print("written", OUT)
