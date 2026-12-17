import frappe
from frappe import _
from frappe.model.document import Document


class DMSSignatureCapture(Document):
	def after_insert(self):
		frappe.get_doc("DMS Document", self.document).add_comment("Info", _("Signature captured by {0}").format(self.signed_by))
