"""Doc event hooks."""

import frappe
from frappe.utils import cint


def file_after_insert(doc, method=None):
	"""A file attached to a DMS Document from the standard sidebar becomes a new document file."""
	if doc.flags.edms_handled or cint(doc.is_folder):
		return
	if doc.attached_to_doctype != "DMS Document" or not doc.attached_to_name or doc.attached_to_field:
		return
	from edms.utils.files import add_file

	action = frappe.cache().get_value(f"edms_file_action:{frappe.session.user}:{doc.attached_to_name}") or "Replace"
	add_file(doc.attached_to_name, doc.file_name, None, action=action, file_doc=doc)


def communication_after_insert(doc, method=None):
	"""Incoming e-mails for accounts configured as an EDMS Email source become documents."""
	if doc.communication_type != "Communication" or doc.sent_or_received != "Received" or not doc.email_account:
		return
	sources = frappe.get_all(
		"DMS Source",
		filters={"enabled": 1, "source_type": "Email", "email_account": doc.email_account},
		pluck="name",
	)
	for source in sources:
		# attachments are saved after the communication is inserted, so process after commit
		frappe.enqueue(
			"edms.tasks.process_email_source",
			queue="long",
			source=source,
			communication=doc.name,
			enqueue_after_commit=True,
		)
