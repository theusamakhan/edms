import frappe
from frappe import _
from frappe.model.document import Document


class DMSFavorite(Document):
	def validate(self):
		if frappe.db.exists("DMS Favorite", {"user": self.user, "document": self.document, "name": ("!=", self.name)}):
			frappe.throw(_("Already a favorite"))
