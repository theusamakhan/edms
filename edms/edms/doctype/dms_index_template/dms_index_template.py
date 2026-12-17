import re

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint


class DMSIndexTemplate(Document):
	def validate(self):
		if not re.fullmatch(r"[a-z0-9_\-]+", self.slug or ""):
			frappe.throw(_("Slug may only contain lower case letters, numbers, '-' and '_'"))
		prev = 0
		for row in self.nodes:
			row.level = max(cint(row.level), 1)
			if row.level > prev + 1:
				frappe.throw(_("Row {0}: level {1} must be at most one deeper than the row above").format(row.idx, row.level))
			prev = row.level

	def on_update(self):
		frappe.clear_cache(doctype="DMS Index Template")
		frappe.enqueue("edms.utils.indexing.rebuild_template", queue="long", template=self.name, enqueue_after_commit=True)

	def on_trash(self):
		from edms.utils.indexing import clear_template

		clear_template(self.name)
