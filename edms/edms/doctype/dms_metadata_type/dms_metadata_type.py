import re

import frappe
from frappe import _
from frappe.model.document import Document


class DMSMetadataType(Document):
	def validate(self):
		if not re.fullmatch(r"[a-z_][a-z0-9_]*", self.metadata_name or ""):
			frappe.throw(_("Internal name may only contain lower case letters, numbers and underscores"))
		if self.validation == "Regular Expression" and self.validation_arguments:
			try:
				re.compile(self.validation_arguments)
			except re.error as e:
				frappe.throw(_("Invalid regular expression: {0}").format(e))

	def on_update(self):
		frappe.clear_cache(doctype="DMS Metadata Type")
