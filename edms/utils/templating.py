"""Jinja templating helpers shared by indexes, workflows, smart links, web links and metadata."""

import frappe
from frappe import _
from frappe.utils import get_datetime


def get_document_context(doc):
	"""Return a plain, template friendly view of a DMS Document."""
	if isinstance(doc, str):
		doc = frappe.get_doc("DMS Document", doc)

	metadata = frappe._dict()
	metadata_labels = frappe._dict()
	for row in doc.get("metadata") or []:
		metadata[row.metadata_type] = row.value or ""
		if row.metadata_label:
			metadata_labels[row.metadata_label] = row.value or ""

	creation = get_datetime(doc.creation) if doc.get("creation") else get_datetime()
	return frappe._dict(
		name=doc.name,
		id=doc.name,
		label=doc.label or "",
		description=doc.description or "",
		document_type=doc.document_type or "",
		language=doc.language or "",
		uuid=doc.uuid or "",
		status=doc.status or "",
		creation=creation,
		datetime_created=creation,
		modified=get_datetime(doc.modified) if doc.get("modified") else creation,
		owner=doc.owner,
		file_name=doc.file_name or "",
		mimetype=doc.mimetype or "",
		file_size=doc.file_size or 0,
		page_count=doc.page_count or 0,
		checksum=doc.checksum or "",
		content=(doc.content or "")[:20000],
		metadata=metadata,
		metadata_by_label=metadata_labels,
		tags=[t.tag for t in doc.get("tags") or []],
		cabinets=[c.cabinet for c in doc.get("cabinets") or []],
		url=frappe.utils.get_url_to_form("DMS Document", doc.name),
	)


def render(template, doc=None, context=None):
	"""Render a user supplied Jinja template string in Frappe's sandboxed environment."""
	if not template:
		return ""
	if ".__" in template:
		frappe.throw(_("Illegal template"))

	from frappe.utils.jinja import get_jenv

	ctx = {}
	if doc is not None:
		ctx["document"] = doc if isinstance(doc, dict) else get_document_context(doc)
	if context:
		ctx.update(context)
	try:
		return get_jenv().from_string(template).render(ctx)
	except Exception as e:
		frappe.throw(_("Error in template <code>{0}</code>: {1}").format(frappe.utils.escape_html(template), e))


def is_truthy(value):
	value = (value or "").strip().lower()
	return value not in ("", "false", "0", "none", "no", "off")


# ---------------------------------------------------------------- jinja hooks
def dms_date(value, fmt="%Y-%m-%d"):
	"""Jinja filter: {{ document.creation|dms_date('%Y') }}"""
	if not value:
		return ""
	return get_datetime(value).strftime(fmt)


def dms_sequence_next(internal_name):
	"""Jinja method: {{ dms_sequence_next('invoice') }}"""
	return frappe.get_doc("DMS Sequence", internal_name).next_value()
