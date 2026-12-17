import os

import frappe
from frappe import _
from frappe.model.document import Document


class DMSSource(Document):
	def validate(self):
		if self.source_type == "Watch Folder" and self.enabled:
			if not self.folder_path or not os.path.isabs(self.folder_path):
				frappe.throw(_("Please enter an absolute folder path"))
		if self.source_type == "Email" and self.enabled and not self.email_account:
			frappe.throw(_("Please select an Email Account"))
