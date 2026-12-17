import frappe
from frappe import _
from frappe.utils.nestedset import NestedSet


class DMSCabinet(NestedSet):
	nsm_parent_field = "parent_dms_cabinet"

	def autoname(self):
		self.name = self.get_full_path()

	def get_full_path(self):
		label = (self.cabinet_name or "").strip()
		if "/" in label:
			frappe.throw(_("Cabinet label cannot contain '/'"))
		if self.parent_dms_cabinet:
			return f"{self.parent_dms_cabinet} / {label}"
		return label

	def validate(self):
		self.full_path = self.name if not self.is_new() else self.get_full_path()
		self.is_group = 1

	def on_update(self):
		super().on_update()
		self.db_set("document_count", frappe.db.count("DMS Document Cabinet", {"cabinet": self.name}), update_modified=False)
