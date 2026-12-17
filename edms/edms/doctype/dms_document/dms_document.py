# Copyright (c) 2026, DeliveryDevs and contributors
# For license information, please see license.txt

import uuid

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, now_datetime


class DMSDocument(Document):
	def before_insert(self):
		self.uuid = self.uuid or str(uuid.uuid4())
		self.status = "Active"
		self.is_stub = 0 if self.latest_file else 1

	def validate(self):
		if not self.label:
			self.label = self.file_name or self.name
		if not cint(frappe.db.get_value("DMS Document Type", self.document_type, "enabled") or 0) and self.is_new():
			frappe.throw(_("Document type {0} is disabled").format(self.document_type))
		self.sync_metadata()
		self.validate_metadata()
		self.dedupe("tags", "tag")
		self.dedupe("cabinets", "cabinet")

	def dedupe(self, table, field):
		seen, rows = set(), []
		for row in self.get(table):
			if row.get(field) and row.get(field) not in seen:
				seen.add(row.get(field))
				rows.append(row)
		self.set(table, rows)

	def sync_metadata(self):
		"""Keep metadata rows in line with the document type (Mayan: metadata of the type)."""
		from edms.utils.metadata import get_default_value

		dt = frappe.get_cached_doc("DMS Document Type", self.document_type)
		required = {r.metadata_type: cint(r.required) for r in dt.metadata}
		existing = {}
		for row in self.metadata:
			existing.setdefault(row.metadata_type, row)
		rows = []
		for r in dt.metadata:
			row = existing.get(r.metadata_type)
			if not row:
				row = self.append("metadata", {"metadata_type": r.metadata_type, "value": get_default_value(r.metadata_type, self)})
			row.required = required[r.metadata_type]
			row.metadata_label = frappe.get_cached_value("DMS Metadata Type", r.metadata_type, "label")
			rows.append(row)
		self.set("metadata", rows)
		for i, row in enumerate(self.metadata, 1):
			row.idx = i

	def validate_metadata(self):
		from edms.utils.metadata import parse_value, validate_value

		skip = frappe.flags.edms_skip_metadata_validation
		for row in self.metadata:
			mt = frappe.get_cached_doc("DMS Metadata Type", row.metadata_type)
			row.value = parse_value(mt, row.value)
			if skip:
				continue
			if cint(row.required) and row.value in (None, ""):
				frappe.throw(_("Metadata {0} is required").format(frappe.bold(mt.label)), title=_("Missing metadata"))
			validate_value(mt, row.value, self)

	def after_insert(self):
		from edms.utils.workflows import launch_workflows

		launch_workflows(self.name)

	def on_update(self):
		from edms.utils.indexing import index_document

		try:
			index_document(self.name)
		except Exception:
			frappe.log_error(title=f"EDMS indexing failed: {self.name}")
		if not self.is_new() and self.has_value_changed("document_type") and self.get_doc_before_save():
			from edms.utils.workflows import launch_workflows

			launch_workflows(self.name)

	def on_trash(self):
		from edms.utils.indexing import remove_document

		remove_document(self.name)
		versions = frappe.get_all("DMS Document Version", filters={"document": self.name}, pluck="name")
		if versions:
			frappe.db.delete("DMS Version Page", {"parent": ("in", versions)})
		instances = frappe.get_all("DMS Workflow Instance", filters={"document": self.name}, pluck="name")
		if instances:
			frappe.db.delete("DMS Workflow Log", {"parent": ("in", instances)})
		for dt in ("DMS Document Version", "DMS Workflow Instance", "DMS Document File", "DMS Favorite", "DMS Checkout", "DMS Signature Capture"):
			frappe.db.delete(dt, {"document": self.name})
		frappe.db.delete("DMS Index Node Document", {"document": self.name})

	def trash(self):
		from edms.utils.indexing import remove_document

		if self.status == "Trashed":
			return
		self.db_set({"status": "Trashed", "trashed_on": now_datetime(), "trashed_by": frappe.session.user})
		remove_document(self.name)
		self.add_comment("Info", _("Moved to trash"))

	def restore(self):
		from edms.utils.indexing import index_document

		if self.status != "Trashed":
			return
		self.db_set({"status": "Active", "trashed_on": None, "trashed_by": None})
		index_document(self.name)
		self.add_comment("Info", _("Restored from trash"))
