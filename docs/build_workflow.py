"""Builds docs/3A-ERPNext-Workflow-Guide.html (client-facing, step-by-step flow with diagrams).

python3 docs/build_workflow.py, then print to PDF with Chrome headless.
"""

from html import escape
from pathlib import Path

OUT = Path(__file__).with_name("3A-ERPNext-Workflow-Guide.html")

C = {  # fill, stroke
	"step": ("#ffffff", "#9aa6bd"),
	"key": ("#14213d", "#14213d"),
	"D": ("#e0f1ef", "#0b6e69"),
	"J": ("#fcebdf", "#b4500f"),
	"R": ("#eae8f8", "#4b3fa7"),
	"soft": ("#f3f5f9", "#9aa6bd"),
}


def box(x, y, w, h, title, sub="", kind="step"):
	fill, stroke = C[kind]
	ink = "#ffffff" if kind == "key" else "#14213d"
	mut = "#c9d1e3" if kind == "key" else "#55607a"
	out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>']
	lines = [title] if isinstance(title, str) else title
	subs = [sub] if isinstance(sub, str) and sub else (sub or [])
	ty = y + (h - (len(lines) * 13 + len(subs) * 12)) / 2 + 11
	for t in lines:
		out.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="10.6" font-weight="700" fill="{ink}">{escape(t)}</text>')
		ty += 13
	for t in subs:
		out.append(f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" font-size="9.2" fill="{mut}">{escape(t)}</text>')
		ty += 12
	return "".join(out)


def arrow(x1, y1, x2, y2, label=""):
	s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#55607a" stroke-width="1.3" marker-end="url(#ah)"/>'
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


def chain(y, items, h=52, gap=18, x0=0):
	w = (720 - x0 - gap * (len(items) - 1)) / len(items)
	out = []
	for i, it in enumerate(items):
		x = x0 + i * (w + gap)
		out.append(box(x, y, w, h, *it))
		if i:
			out.append(arrow(x - gap, y + h / 2, x - 1, y + h / 2))
	return "".join(out)


def swimlane(lanes, steps, cols=5, lane_h=62, note=""):
	"""lanes: [(label, kind)]; steps: [(lane, col, title, sub)] joined in order by arrows."""
	lx, bh = 84, 44
	cw = (720 - lx) / cols
	bw = cw - 12
	out = []
	for i, (label, kind) in enumerate(lanes):
		y = i * lane_h
		out.append(f'<rect x="0" y="{y}" width="720" height="{lane_h}" fill="{C[kind][0] if kind != "step" else "#ffffff"}" opacity=".45"/>')
		out.append(f'<text x="6" y="{y + lane_h / 2 + 4}" font-size="10.2" font-weight="700" fill="{C[kind][1]}">{escape(label)}</text>')
		if i:
			out.append(f'<line x1="0" y1="{y}" x2="720" y2="{y}" stroke="#d5dbe6"/>')
	pos = []
	for n, (lane, col, title, sub) in enumerate(steps, 1):
		x, y = lx + col * cw + 8, lane * lane_h + (lane_h - bh) / 2
		out.append(box(x, y, bw, bh, f"{n}. {title}", sub, lanes[lane][1] if lanes[lane][1] != "step" else "step"))
		pos.append((x, y))
	for (x1, y1), (x2, y2) in zip(pos, pos[1:]):
		if y1 == y2:
			out.append(arrow(x1 + bw, y1 + bh / 2, x2 - 1, y2 + bh / 2))
		elif x1 == x2:
			out.append(arrow(x1 + bw / 2, y1 + (bh if y2 > y1 else 0), x2 + bw / 2, y2 + (0 if y2 > y1 else bh)))
		else:
			# L-shape: leave from the right side, enter the next box from above or below.
			ye = y2 if y2 > y1 else y2 + bh
			out.append(path([(x1 + bw, y1 + bh / 2), (x2 + bw / 2, y1 + bh / 2), (x2 + bw / 2, ye)]))
	h = len(lanes) * lane_h
	if note:
		out.append(f'<text x="0" y="{h + 16}" font-size="9.6" fill="#55607a">{escape(note)}</text>')
		h += 22
	return svg(h, "".join(out))


SALES, WH, ACC, MGR = ("Salesman", "J"), ("Warehouse", "D"), ("Accounts", "R"), ("Manager", "soft")

# ---------- Diagrams ----------

d_overview = svg(250, "".join([
	'<text x="0" y="12" font-size="10.5" font-weight="700" fill="#14213d">Once, before go-live</text>',
	chain(20, [
		(["1. Company setup"], ["warehouses, users,", "cost centres"], "soft"),
		(["2. Item series"], ["AW, TR, NP …"], "soft"),
		(["3. Items"], ["name typed, code", "given by series"], "soft"),
		(["4. Customers"], ["each assigned to", "its salesman"], "soft"),
	], h=54),
	'<text x="0" y="104" font-size="10.5" font-weight="700" fill="#14213d">Every order</text>',
	chain(112, [
		(["5. Check stock"], ["stock and selling", "price report"], "J"),
		(["6. Quotation"], "optional", "J"),
		(["7. Sales Order"], ["picks the source", "warehouse"], "J"),
		(["8. Delivery Note"], ["stock goes out at", "average cost"], "D"),
		(["9. Sales Invoice"], "", "R"),
		(["10. Payment"], "", "R"),
	], h=54),
	'<text x="0" y="196" font-size="10.5" font-weight="700" fill="#14213d">Running alongside</text>',
	chain(204, [
		(["Stock transfer"], ["between warehouses,", "transport in cost"], "D"),
		(["Employee expenses"], ["booked to his", "own cost centre"], "R"),
		(["11. Reports"], ["salesman profit,", "stock, GP, P&L"], "key"),
	], h=44),
]))

d_item = svg(190, "".join([
	'<text x="0" y="12" font-size="10.5" font-weight="700" fill="#14213d">Create an item</text>',
	chain(20, [
		(["Stock › Item › New"], "", "step"),
		(["Select series"], "e.g. AW", "step"),
		(["Type item name"], "Window Frame 120x100", "step"),
		(["Save"], "", "step"),
		(["Code given"], ["next free number", "e.g. AW-0010"], "key"),
	], h=50),
	'<text x="0" y="104" font-size="10.5" font-weight="700" fill="#14213d">Move an item to another series</text>',
	chain(112, [
		(["Open item AW-0008"], "", "step"),
		(["Change Code Series"], "button, pick NP", "step"),
		(["New code NP-0003"], ["renamed in every", "document"], "key"),
		(["AW-0008 now free"], ["next new AW item", "takes AW-0008"], "soft"),
	], h=50),
	'<text x="0" y="184" font-size="9.6" fill="#55607a">The system always gives the lowest free number in the series, starting at 0001. Each series shows its next code on the Item Code Series list.</text>',
]))

d_customer = svg(150, "".join([
	chain(10, [
		(["Selling › Customer › New"], "Manager", "soft"),
		(["Sales Team table"], ["add salesman", "(50/50 if shared)"], "soft"),
		(["Save"], "", "step"),
		(["Only that salesman sees it"], ["and its quotations, orders,", "invoices"], "key"),
	], h=54),
	box(0, 86, 350, 48, ["Salesman 1 (Jeddah)"], "sees Customers A, B, D only", "J"),
	box(370, 86, 350, 48, ["Salesman 2 (Jeddah)"], "sees Customer C only (not A, B, D)", "J"),
]))

d_routes = svg(232, "".join([
	box(0, 86, 120, 56, ["Customer orders"], "via Jeddah salesman", "J"),
	arrow(120, 114, 150, 114),
	box(150, 80, 150, 68, ["Stock in Jeddah?"], ["salesman checks the", "stock report"], "key"),
	path([(300, 114), (320, 114), (320, 30), (420, 30)], "Yes", 326, 24),
	path([(320, 114), (420, 114)], "No, needed now", 326, 108),
	path([(320, 114), (320, 198), (420, 198)], "No, can wait", 326, 192),
	box(420, 6, 300, 50, ["Route A: sell from Jeddah"], "Order › Delivery from Jeddah › Invoice", "J"),
	box(420, 89, 300, 50, ["Route B: Dammam supplies"], ["Order with source Dammam ›", "Delivery from Dammam › Invoice"], "D"),
	box(420, 172, 300, 50, ["Route C: restock Jeddah first"], ["Request › Transfer › Receive (+ transport)", "then Route A"], "soft"),
]))

d_route_a = swimlane([SALES, WH, ACC], [
	(0, 0, "Quotation", "optional"),
	(0, 1, "Sales Order", "warehouse Jeddah"),
	(1, 2, "Delivery Note", "from Jeddah"),
	(2, 3, "Sales Invoice", "from the order"),
	(2, 4, "Payment Entry", "cash / bank"),
], note="The cost of goods is taken automatically at Jeddah's average cost when the Delivery Note is submitted.")

d_route_b = swimlane([SALES, WH, ACC], [
	(0, 0, "Sales Order", "warehouse Dammam"),
	(1, 1, "Order received", "Dammam packs"),
	(1, 2, "Delivery Note", "Dammam, avg cost 80"),
	(0, 3, "Deliver", "to the customer"),
	(2, 4, "Invoice + Pay", "income to Main"),
], note="Dammam's average cost (e.g. 80) is used, not Jeddah's. Profit stays with the Jeddah salesman who made the sale.")

d_route_c = swimlane([("Jeddah wh.", "J"), ("Dammam wh.", "D"), ("In transit", "soft")], [
	(0, 0, "Request", "Jeddah needs 10"),
	(1, 1, "Send stock", "Dammam › transit"),
	(2, 2, "Goods in transit", "on the road"),
	(0, 3, "End Transit", "+ transport SAR 50"),
	(0, 4, "Jeddah stock", "new average 88.33"),
], note="Enter transport only on the receiving entry (End Transit). It is added to the item cost in Jeddah.")

d_expense = svg(110, chain(10, [
	(["Expense happens"], ["travel, phone,", "fuel for a salesman"], "step"),
	(["Accounts › Journal Entry"], ["or Purchase Invoice"], "R"),
	(["Cost Center"], ["pick the salesman's", "own cost centre"], "key"),
	(["Salesman Profit report"], ["GP − his expenses", "= net profit"], "R"),
], h=56) + '<text x="0" y="90" font-size="9.6" fill="#55607a">Each salesman has his own cost centre (on his Employee record). Sales themselves always go to Main - 3A.</text>')

# ---------- Content ----------

ROLES = [
	("Manager", "Items and series, customers and salesman assignment, all reports including profit."),
	("Salesman", "Stock and selling-price report, his own customers, quotations and sales orders. Cannot see cost, purchase price, accounts or other salesmen's customers."),
	("Warehouse (Dammam / Jeddah)", "Delivery Notes, Material Requests, stock transfers, stock reports."),
	("Accounts", "Sales Invoices, payments, expenses, accounting reports."),
]

STEPS = [
	("5", "Check stock", "Salesman", "Reports › Stock and Selling Price", "Shows stock in every warehouse and the selling price. No cost or purchase price."),
	("6", "Quotation (optional)", "Salesman", "Selling › Quotation › New", "Customer, items, qty. Submit and send to the customer."),
	("7", "Sales Order", "Salesman", "From the quotation: Create › Sales Order, or Selling › Sales Order › New", "Choose the warehouse the goods will come from (Jeddah or Dammam). Cost centre is always Main."),
	("8", "Delivery Note", "Warehouse", "From the order: Create › Delivery", "Submitting takes the stock out at that warehouse's average cost."),
	("9", "Sales Invoice", "Accounts", "From the order or delivery: Create › Sales Invoice", "Taxes are applied from the selected Sales Taxes template."),
	("10", "Payment", "Accounts", "From the invoice: Create › Payment", "Cash or bank receipt against the invoice."),
	("11", "Reports", "Manager", "Reports › Salesman Profit · Gross Profit · Profit and Loss", "Profit by sales order and by salesman, after his expenses."),
]

REPORTS = [
	("Stock and Selling Price", "Salesman, warehouse, manager", "Stock per warehouse with selling price, no cost."),
	("Salesman Profit", "Manager, accounts", "Per sales order: sales, cost, gross profit, GP %. Per salesman: GP minus his expenses."),
	("Stock Balance", "Warehouse, manager", "Quantity and value per warehouse (click Generate New Report)."),
	("Gross Profit / Profit and Loss", "Manager, accounts", "Standard ERPNext reports."),
]


def fig(diagram, cap):
	return f'<div class="fig">{diagram}<div class="cap">{escape(cap)}</div></div>'


html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>3A Multicompany — ERPNext workflow guide</title>
<style>
@page{{size:A4;margin:15mm}}
*{{box-sizing:border-box;margin:0;padding:0}}
html{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:"Noto Sans","Open Sans",Ubuntu,Arial,sans-serif;color:#14213d;font-size:10pt;line-height:1.45}}
h1{{font-size:21pt;line-height:1.2;letter-spacing:-.3px}}
h2{{font-size:14pt;margin:16px 0 6px;padding-top:6px;border-top:2px solid #14213d;break-after:avoid}}
p{{margin:4px 0}}
.mut{{color:#55607a}}
table{{width:100%;border-collapse:collapse;margin:6px 0 8px}}
th{{text-align:left;font-size:8.6pt;color:#55607a;font-weight:600;padding:3px 8px 3px 0;border-bottom:1.5px solid #14213d}}
td{{padding:4px 8px 4px 0;border-bottom:1px solid #d5dbe6;vertical-align:top}}
tr{{break-inside:avoid}}
ol,ul{{padding-left:18px}}li{{margin:3px 0}}
.fig{{margin:8px 0 10px;break-inside:avoid}}
.fig .cap{{font-size:8.8pt;color:#55607a;margin-top:2px}}
.legend span{{display:inline-block;font-size:8.6pt;padding:1px 8px;border-radius:3px;margin-right:6px;border:1px solid}}
.pb{{break-before:page}}
.n{{display:inline-block;width:20px;height:20px;line-height:20px;text-align:center;border-radius:50%;background:#14213d;color:#fff;font-size:9pt;font-weight:700}}
</style></head><body>

<div class="mut" style="font-size:9pt">3A Multicompany For Trading · prepared by Acube · December 2026</div>
<h1>ERPNext workflow guide</h1>
<p class="mut">How work moves through ERPNext, step by step: what comes first, who does it, and where in the system.</p>

<h2>The whole flow at a glance</h2>
{fig(d_overview, "Figure 1. Steps 1 to 4 are done once. Steps 5 to 10 repeat for every order. Transfers and expenses happen whenever needed and all feed the reports.")}
<p class="legend"><span style="background:#fcebdf;border-color:#b4500f">Salesman</span><span style="background:#e0f1ef;border-color:#0b6e69">Warehouse</span><span style="background:#eae8f8;border-color:#4b3fa7">Accounts</span><span style="background:#f3f5f9;border-color:#9aa6bd">Manager / setup</span></p>

<h2>Who does what</h2>
<table><tr><th style="width:26%">Role</th><th>Works on</th></tr>
{"".join(f"<tr><td><b>{escape(r)}</b></td><td>{escape(w)}</td></tr>" for r, w in ROLES)}
</table>

<h2 class="pb"><span class="n">1</span> Setup, done once</h2>
<p>Company <b>3A Multicompany For Trading</b>, currency SAR, three warehouses (<b>Dammam</b>, <b>Jeddah</b>, <b>Riyadh</b>) plus <b>Goods In Transit</b>, one main cost centre for sales (<b>Main - 3A</b>), one cost centre per salesman for expenses, and a user for each person with the right role. Acube prepares this; 3A confirms the list of users and warehouses.</p>

<h2><span class="n">2</span><span class="n">3</span> Item series and items</h2>
<p>Each item series (AW, TR, NP …) is created once under <b>Item Code Series</b>. When an item is created you only pick the series and type the name; the code is given by the system.</p>
{fig(d_item, "Figure 2. Item code from the series, and moving an item to another series.")}

<h2><span class="n">4</span> Customers and their salesman</h2>
<p>The manager creates the customer and adds the salesman in the <b>Sales Team</b> table. From then on only that salesman (or both, if shared) sees the customer and its documents, even if other salesmen work from the same warehouse.</p>
{fig(d_customer, "Figure 3. Customer assignment controls what each salesman can see.")}

<h2 class="pb">5 – 10 &nbsp;Every order</h2>
<ol start="5">
{"".join(f"<li><b>{escape(t)}</b> <span class='mut'>({escape(who)})</span><br><span class='mut'>Where:</span> {escape(where)}<br>{escape(what)}</li>" for _, t, who, where, what in STEPS[:-1])}
</ol>

<h2>Which route? Decided at the Sales Order</h2>
{fig(d_routes, "Figure 4. The salesman picks the route based on where the stock is.")}

<h2 class="pb">Route A: sell from the salesman's own warehouse</h2>
{fig(d_route_a, "Figure 5. Route A, everything from Jeddah.")}

<h2>Route B: another warehouse supplies the customer</h2>
{fig(d_route_b, "Figure 6. Route B, Jeddah salesman sells, Dammam supplies.")}

<h2>Route C: transfer stock between warehouses</h2>
{fig(d_route_c, "Figure 7. Route C, Dammam sends 10 units to Jeddah with SAR 50 transport.")}
<table><tr><th>Jeddah stock</th><th>Qty</th><th>Cost</th></tr>
<tr><td>Already in Jeddah</td><td>20</td><td>20 × 90 = 1,800</td></tr>
<tr><td>Received from Dammam</td><td>10</td><td>10 × 80 = 800</td></tr>
<tr><td>Transport</td><td></td><td>50</td></tr>
<tr><td><b>New Jeddah average</b></td><td><b>30</b></td><td><b>2,650 ÷ 30 = 88.33</b></td></tr></table>

<h2 class="pb">Employee expenses</h2>
{fig(d_expense, "Figure 8. Expenses go to the salesman's own cost centre, so his net profit can be shown.")}

<h2><span class="n">11</span> Reports</h2>
<table><tr><th style="width:28%">Report</th><th style="width:24%">Who sees it</th><th>Shows</th></tr>
{"".join(f"<tr><td><b>{escape(a)}</b></td><td>{escape(b)}</td><td>{escape(c)}</td></tr>" for a, b, c in REPORTS)}
</table>

<h2>Remember</h2>
<ul>
<li>Pick the <b>source warehouse</b> on the Sales Order: it decides which stock and which average cost are used.</li>
<li>Transport on a transfer goes on the <b>receiving</b> entry (End Transit) only.</li>
<li>A salesman cannot change submitted orders or anything that affects accounts; ask the manager or accounts.</li>
<li>Item codes are never typed: pick the series and the system gives the code.</li>
</ul>

</body></html>"""

OUT.write_text(html)
print("wrote", OUT)
