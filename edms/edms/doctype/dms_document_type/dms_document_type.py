import frappe
from frappe import _
from frappe.model.document import Document


class DMSDocumentType(Document):
	def validate(self):
		seen = set()
		for row in self.metadata:
			if row.metadata_type in seen:
				frappe.throw(_("Metadata type {0} added twice").format(row.metadata_type))
			seen.add(row.metadata_type)

	def on_trash(self):
		if frappe.db.exists("DMS Document", {"document_type": self.name}):
			frappe.throw(_("Document type {0} is used by documents").format(self.name))
