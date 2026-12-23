import re

import frappe
from frappe.model.document import Document


class ItemCodeSeries(Document):
	def validate(self):
		self.prefix = (self.prefix or "").strip().upper().rstrip("-")
		if not re.fullmatch(r"[A-Z0-9]+", self.prefix):
			frappe.throw("Prefix may use only letters and digits, for example AW")
		if not 1 <= (self.digits or 0) <= 10:
			frappe.throw("Digits must be between 1 and 10")
		from a3_3a_trading.item_code import next_code

		self.next_code = next_code(self.prefix, self.digits)
