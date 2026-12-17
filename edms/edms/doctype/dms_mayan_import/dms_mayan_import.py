import frappe
from frappe.model.document import Document


class DMSMayanImport(Document):
	@frappe.whitelist()
	def start_import(self):
		frappe.only_for(("System Manager", "DMS Manager"))
		self.save()
		frappe.db.set_value(self.doctype, None, "status", "Queued")
		frappe.enqueue("edms.mayan_import.run_import", queue="long", timeout=7200, enqueue_after_commit=True)
		return True
