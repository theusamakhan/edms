import frappe
from frappe.model.document import Document
from frappe.utils import cint


class DMSSequence(Document):
	def next_value(self):
		value = frappe.db.sql("select value, increment from `tabDMS Sequence` where name=%s for update", self.name)[0]
		new = cint(value[0]) + (cint(value[1]) or 1)
		frappe.db.set_value("DMS Sequence", self.name, "value", new, update_modified=False)
		return new
