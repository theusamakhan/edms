"""Whitelisted API used by the desk UI (forms, list view, dashboard page)."""

import json
import re

import frappe
from frappe import _
from frappe.utils import add_to_date, cint, escape_html, now_datetime

DOC = "DMS Document"


def _json(value, default=None):
	if value in (None, ""):
		return default
	if isinstance(value, str):
		try:
			return json.loads(value)
		except ValueError:
			return default
	return value


def has_app_permission():
	roles = set(frappe.get_roles())
	return bool(roles & {"DMS User", "DMS Manager", "System Manager"})


def _doc(name, ptype="read"):
	doc = frappe.get_doc(DOC, name)
	doc.check_permission(ptype)
	return doc


# ---------------------------------------------------------------- upload
@frappe.whitelist(methods=["POST"])
def upload_documents():
	"""Multipart upload: files[] + document_type, label, description, language, metadata (json),
	cabinets (json list), tags (json list), uncompress (0/1)."""
	from edms.utils.files import create_documents

	frappe.has_permission(DOC, "create", throw=True)
	form = frappe.form_dict
	files = [(f.filename, f.stream.read()) for f in frappe.request.files.getlist("files")]
	if not files:
		frappe.throw(_("No files received"))
	docs = create_documents(
		files,
		document_type=form.document_type,
		label=form.label,
		description=form.description,
		language=form.language,
		metadata=_json(form.metadata, {}),
		cabinets=_json(form.cabinets, []),
		tags=_json(form.tags, []),
		uncompress=cint(form.uncompress),
		comment=form.comment,
	)
	return [{"name": d.name, "label": d.label} for d in docs]


@frappe.whitelist(methods=["POST"])
def upload_document_file():
	"""Multipart upload of a new file for an existing document: document, action, comment, file."""
	from edms.utils.files import add_file

	form = frappe.form_dict
	doc = _doc(form.document, "write")
	f = frappe.request.files.get("file")
	if not f:
		frappe.throw(_("No file received"))
	df = add_file(doc, f.filename, f.stream.read(), action=form.action or "Replace", comment=form.comment)
	return df.name


@frappe.whitelist()
def get_upload_setup(document_type=None):
	from edms.utils.metadata import get_document_type_metadata

	settings = frappe.get_cached_doc("DMS Settings")
	document_type = document_type or settings.default_document_type
	quick_labels = []
	if document_type:
		quick_labels = [
			r.label for r in frappe.get_cached_doc("DMS Document Type", document_type).quick_labels if cint(r.enabled)
		]
	return {
		"document_type": document_type,
		"metadata": get_document_type_metadata(document_type),
		"quick_labels": quick_labels,
		"uncompress": settings.uncompress_archives or "Ask",
	}


# ---------------------------------------------------------------- dashboard
@frappe.whitelist()
def get_home_data():
	user = frappe.session.user
	limit = cint(frappe.db.get_single_value("DMS Settings", "recent_documents_count")) or 10
	fields = ["name", "label", "document_type", "mimetype", "creation", "modified", "file_name"]

	viewed = frappe.db.sql(
		"""select reference_name, max(creation) as viewed_on from `tabView Log`
		where reference_doctype=%s and viewed_by=%s group by reference_name
		order by viewed_on desc limit %s""",
		(DOC, user, limit * 2),
		as_dict=True,
	)
	recent_accessed = []
	if viewed:
		docs = {
			d.name: d
			for d in frappe.get_list(
				DOC, filters={"name": ("in", [v.reference_name for v in viewed]), "status": "Active"}, fields=fields
			)
		}
		for v in viewed:
			if v.reference_name in docs:
				d = docs[v.reference_name]
				d["viewed_on"] = v.viewed_on
				recent_accessed.append(d)
		recent_accessed = recent_accessed[:limit]

	recent_created = frappe.get_list(
		DOC, filters={"status": "Active"}, fields=fields, order_by="creation desc", limit_page_length=limit
	)
	fav_names = frappe.get_all(
		"DMS Favorite", filters={"user": user}, pluck="document", order_by="creation desc", limit=limit * 2
	)
	favorites = (
		frappe.get_list(DOC, filters={"name": ("in", fav_names), "status": "Active"}, fields=fields)
		if fav_names
		else []
	)

	now = now_datetime()
	announcements = [
		a
		for a in frappe.get_all(
			"DMS Announcement",
			filters={"enabled": 1},
			fields=["name", "label", "text", "start_datetime", "end_datetime"],
			order_by="creation desc",
		)
		if (not a.start_datetime or a.start_datetime <= now) and (not a.end_datetime or a.end_datetime >= now)
	]

	def count(filters):
		return len(frappe.get_list(DOC, filters=filters, pluck="name", limit_page_length=0))

	from collections import Counter

	type_counts = Counter(frappe.get_list(DOC, filters={"status": "Active"}, pluck="document_type", limit_page_length=0))
	by_type = [{"document_type": k, "count": v} for k, v in type_counts.most_common()]
	return {
		"recently_accessed": recent_accessed,
		"recently_created": recent_created,
		"favorites": favorites,
		"announcements": announcements,
		"stats": {
			"total": count({"status": "Active"}),
			"trashed": count({"status": "Trashed"}),
			"checked_out": count({"checked_out": 1}),
			"my_checkouts": count({"checked_out": 1, "checked_out_by": user}),
			"pending_workflows": len(
				frappe.get_list("DMS Workflow Instance", filters={"completion": ("<", 100)}, pluck="name", limit_page_length=0)
			),
		},
		"by_type": by_type,
		"cabinets": frappe.get_list(
			"DMS Cabinet",
			filters={"parent_dms_cabinet": ("is", "not set")},
			fields=["name", "cabinet_name", "document_count"],
			order_by="cabinet_name asc",
		),
		"can_create": frappe.has_permission(DOC, "create"),
	}


def _match_term(term):
	"""Names of documents where any searchable field contains term."""
	like = "%" + term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
	return set(
		frappe.db.sql_list(
			"""select name from `tabDMS Document` where label like %(q)s or description like %(q)s
				or file_name like %(q)s or content like %(q)s or name like %(q)s or document_type like %(q)s
				or uuid like %(q)s
			union select parent from `tabDMS Document Metadata` where value like %(q)s or metadata_label like %(q)s
			union select parent from `tabDMS Document Tag` where tag like %(q)s
			union select parent from `tabDMS Document Cabinet` where cabinet like %(q)s
			union select document from `tabDMS Document File` where filename like %(q)s or content like %(q)s""",
			{"q": like},
		)
	)


def search_names(query):
	"""All documents matching every word of query (any field). None when query is empty."""
	terms = [t for t in re.split(r"\s+", (query or "").strip()) if t]
	if not terms:
		return None
	names = None
	for term in terms[:10]:
		found = _match_term(term)
		names = found if names is None else names & found
		if not names:
			break
	return names or set()


@frappe.whitelist()
def search_documents(query, document_type=None, limit=50):
	"""Full text search over label, description, file names, extracted/OCR content, metadata, tags,
	cabinets and document type. Every word must match (in any field)."""
	names = search_names(query)
	if not names:
		return []
	filters = {"name": ("in", list(names)), "status": "Active"}
	if document_type:
		filters["document_type"] = document_type
	docs = frappe.get_list(
		DOC,
		filters=filters,
		fields=["name", "label", "document_type", "mimetype", "creation", "file_name", "content", "description"],
		order_by="modified desc",
		limit_page_length=cint(limit) or 50,
	)
	terms = [t for t in re.split(r"\s+", query.strip()) if t]
	rx = re.compile("|".join(re.escape(t) for t in terms), re.I)
	for d in docs:
		text = d.pop("content") or ""
		m = rx.search(text)
		if m:
			start = max(m.start() - 80, 0)
			snippet = escape_html(text[start : m.end() + 120])
			d["snippet"] = rx.sub(lambda x: f"<mark>{x.group(0)}</mark>", snippet)
		elif d.description:
			d["snippet"] = escape_html(d.description[:200])
		d.pop("description", None)
	return docs


@frappe.whitelist()
def reprocess_documents(only_missing=1):
	"""Queue text extraction / OCR again (default: only documents without text)."""
	if not ({"DMS Manager", "System Manager"} & set(frappe.get_roles())):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	filters = {"latest_file": ("is", "set")}
	if cint(only_missing):
		filters["ocr_status"] = ("in", ["", "No Text", "Failed", "Pending"])
	rows = frappe.get_all(DOC, filters=filters, fields=["name", "latest_file"])
	for r in rows:
		frappe.db.set_value(DOC, r.name, "ocr_status", "Pending", update_modified=False)
		frappe.enqueue(
			"edms.utils.content.extract_document_file",
			queue="long",
			timeout=1800,
			document_file=r.latest_file,
			enqueue_after_commit=True,
		)
	return len(rows)


# ---------------------------------------------------------------- document panel
@frappe.whitelist()
def get_document_panel(document):
	from edms.utils.smart_links import get_smart_links, get_web_links
	from edms.utils.workflows import get_available_transitions, get_templates_for

	doc = _doc(document)
	user = frappe.session.user

	files = frappe.get_all(
		"DMS Document File",
		filters={"document": doc.name},
		fields=["name", "filename", "file", "mimetype", "size", "page_count", "action", "comment", "is_latest", "creation", "owner"],
		order_by="creation desc",
	)
	versions = frappe.get_all(
		"DMS Document Version",
		filters={"document": doc.name},
		fields=["name", "version_number", "active", "comment", "page_count", "creation", "owner"],
		order_by="version_number desc",
	)

	instances = []
	launched = set()
	for inst in frappe.get_all("DMS Workflow Instance", filters={"document": doc.name}, pluck="name"):
		i = frappe.get_doc("DMS Workflow Instance", inst)
		launched.add(i.workflow_template)
		tpl = frappe.get_cached_doc("DMS Workflow Template", i.workflow_template)
		state = next((s for s in tpl.states if s.state_name == i.current_state), None)
		instances.append(
			{
				"name": i.name,
				"workflow_template": i.workflow_template,
				"workflow_label": tpl.label,
				"current_state": i.current_state,
				"state_color": state.color if state else "Gray",
				"completion": i.completion,
				"state_entered_on": i.state_entered_on,
				"transitions": get_available_transitions(i) if doc.has_permission("write") else [],
				"log": [l.as_dict() for l in reversed(i.log)][:20],
				"states": [s.state_name for s in tpl.states],
			}
		)
	launchable = [
		{"name": t.name, "label": t.label}
		for t in get_templates_for(doc.document_type)
		if t.name not in launched
	]

	duplicates = []
	if doc.checksum:
		duplicates = frappe.get_list(
			DOC,
			filters={"checksum": doc.checksum, "name": ("!=", doc.name)},
			fields=["name", "label", "status", "document_type"],
		)

	index_entries = frappe.db.sql(
		"""select n.name, n.full_path, n.index_template from `tabDMS Index Node Document` d
		join `tabDMS Index Node` n on n.name=d.parent where d.document=%s order by n.full_path""",
		doc.name,
		as_dict=True,
	)

	signatures = frappe.get_all(
		"DMS Signature Capture",
		filters={"document": doc.name},
		fields=["name", "internal_name", "text", "signature", "signed_by", "signed_on"],
		order_by="creation desc",
	)

	checkout = None
	if doc.checked_out:
		checkout = frappe.db.get_value(
			"DMS Checkout",
			{"document": doc.name, "status": "Active"},
			["name", "user", "checkout_on", "expiration", "block_new_file"],
			as_dict=True,
		)

	return {
		"files": files,
		"versions": versions,
		"workflows": instances,
		"launchable_workflows": launchable,
		"smart_links": get_smart_links(doc.name),
		"web_links": get_web_links(doc.name),
		"duplicates": duplicates,
		"index_entries": index_entries,
		"signatures": signatures,
		"checkout": checkout,
		"is_favorite": bool(frappe.db.exists("DMS Favorite", {"user": user, "document": doc.name})),
		"can_write": doc.has_permission("write"),
		"is_manager": bool({"DMS Manager", "System Manager"} & set(frappe.get_roles())),
		"default_checkout_hours": cint(frappe.db.get_single_value("DMS Settings", "default_checkout_hours")) or 24,
	}


# ---------------------------------------------------------------- favorites
@frappe.whitelist()
def toggle_favorite(document):
	_doc(document)
	name = frappe.db.get_value("DMS Favorite", {"user": frappe.session.user, "document": document})
	if name:
		frappe.delete_doc("DMS Favorite", name, ignore_permissions=True)
		return False
	frappe.get_doc({"doctype": "DMS Favorite", "user": frappe.session.user, "document": document}).insert(
		ignore_permissions=True
	)
	return True


# ---------------------------------------------------------------- checkout
@frappe.whitelist()
def checkout_document(document, hours=None, block_new_file=1):
	doc = _doc(document, "write")
	if doc.checked_out:
		frappe.throw(_("Document is already checked out by {0}").format(doc.checked_out_by))
	hours = cint(hours) or cint(frappe.db.get_single_value("DMS Settings", "default_checkout_hours")) or 24
	expiration = add_to_date(now_datetime(), hours=hours)
	frappe.get_doc(
		{
			"doctype": "DMS Checkout",
			"document": doc.name,
			"user": frappe.session.user,
			"checkout_on": now_datetime(),
			"expiration": expiration,
			"block_new_file": cint(block_new_file),
			"status": "Active",
		}
	).insert(ignore_permissions=True)
	doc.db_set(
		{
			"checked_out": 1,
			"checked_out_by": frappe.session.user,
			"checkout_expiration": expiration,
			"block_new_file": cint(block_new_file),
		}
	)
	doc.add_comment("Info", _("Checked out until {0}").format(frappe.utils.format_datetime(expiration)))
	return True


@frappe.whitelist()
def checkin_document(document, force=0):
	doc = _doc(document, "write")
	if not doc.checked_out:
		frappe.throw(_("Document is not checked out"))
	forced = doc.checked_out_by != frappe.session.user
	if forced and not ({"DMS Manager", "System Manager"} & set(frappe.get_roles())):
		frappe.throw(_("Only {0} or a DMS Manager can check in this document").format(doc.checked_out_by))
	release_checkout(doc, forced=forced)
	return True


def release_checkout(doc, forced=False, status="Checked In"):
	for name in frappe.get_all("DMS Checkout", filters={"document": doc.name, "status": "Active"}, pluck="name"):
		frappe.db.set_value(
			"DMS Checkout",
			name,
			{
				"status": status,
				"checked_in_on": now_datetime(),
				"checked_in_by": frappe.session.user,
				"forced": 1 if forced else 0,
			},
		)
	doc.db_set({"checked_out": 0, "checked_out_by": None, "checkout_expiration": None, "block_new_file": 0})
	doc.add_comment("Info", _("Checked in") + (" (" + _("forced") + ")" if forced else "") if status == "Checked In" else _("Check-out expired"))


# ---------------------------------------------------------------- trash
@frappe.whitelist()
def trash_documents(documents):
	names = _json(documents, documents if isinstance(documents, list) else [documents])
	for name in names:
		_doc(name, "write").trash()
	return len(names)


@frappe.whitelist()
def restore_documents(documents):
	names = _json(documents, documents if isinstance(documents, list) else [documents])
	for name in names:
		_doc(name, "write").restore()
	return len(names)


@frappe.whitelist()
def delete_documents(documents):
	names = _json(documents, documents if isinstance(documents, list) else [documents])
	for name in names:
		doc = _doc(name, "delete")
		if doc.status != "Trashed":
			frappe.throw(_("Move {0} to the trash before deleting it").format(doc.label))
		frappe.delete_doc(DOC, name)
	return len(names)


@frappe.whitelist()
def empty_trash():
	frappe.has_permission(DOC, "delete", throw=True)
	names = frappe.get_list(DOC, filters={"status": "Trashed"}, pluck="name", limit_page_length=0)
	for name in names:
		frappe.delete_doc(DOC, name)
	return len(names)


# ---------------------------------------------------------------- bulk organize
@frappe.whitelist()
def bulk_add(documents, tags=None, cabinets=None):
	names = _json(documents, [])
	tags = _json(tags, [])
	cabinets = _json(cabinets, [])
	for name in names:
		doc = _doc(name, "write")
		have_t = {t.tag for t in doc.tags}
		have_c = {c.cabinet for c in doc.cabinets}
		for t in tags:
			if t not in have_t:
				doc.append("tags", {"tag": t})
		for c in cabinets:
			if c not in have_c:
				doc.append("cabinets", {"cabinet": c})
		doc.save()
	return len(names)


@frappe.whitelist()
def bulk_remove(documents, tags=None, cabinets=None):
	names = _json(documents, [])
	tags = set(_json(tags, []))
	cabinets = set(_json(cabinets, []))
	for name in names:
		doc = _doc(name, "write")
		doc.tags = [t for t in doc.tags if t.tag not in tags]
		doc.cabinets = [c for c in doc.cabinets if c.cabinet not in cabinets]
		doc.save()
	return len(names)


# ---------------------------------------------------------------- workflows
@frappe.whitelist()
def workflow_transition(instance, transition, comment=None, data=None):
	from edms.utils.workflows import do_transition

	inst = do_transition(instance, transition, comment=comment, data=_json(data, {}))
	return inst.current_state


@frappe.whitelist()
def launch_workflow(document, workflow_template):
	from edms.utils.workflows import launch

	_doc(document, "write")
	return launch(document, workflow_template).name


@frappe.whitelist()
def reset_workflow(instance):
	inst = frappe.get_doc("DMS Workflow Instance", instance)
	_doc(inst.document, "delete")
	frappe.delete_doc("DMS Workflow Instance", instance, ignore_permissions=True)
	return True


# ---------------------------------------------------------------- versions / files / content
@frappe.whitelist()
def activate_version(version):
	v = frappe.get_doc("DMS Document Version", version)
	_doc(v.document, "write")
	frappe.db.sql("update `tabDMS Document Version` set active=0 where document=%s", v.document)
	v.db_set("active", 1)
	return True


@frappe.whitelist()
def revert_to_file(document_file):
	"""Make an older file the latest one again (creates a new version)."""
	from edms.utils.files import add_file, get_file_content

	df = frappe.get_doc("DMS Document File", document_file)
	doc = _doc(df.document, "write")
	return add_file(doc, df.filename, get_file_content(df), action="Replace", comment=_("Reverted to {0}").format(df.name)).name


@frappe.whitelist()
def delete_document_file(document_file):
	df = frappe.get_doc("DMS Document File", document_file)
	doc = _doc(df.document, "write")
	if frappe.db.count("DMS Document File", {"document": doc.name}) <= 1:
		frappe.throw(_("A document must keep at least one file"))
	version_names = frappe.get_all(
		"DMS Version Page", filters={"document_file": df.name, "parenttype": "DMS Document Version"}, pluck="parent"
	)
	for v in set(version_names):
		frappe.db.delete("DMS Version Page", {"parent": v})
		frappe.db.delete("DMS Document Version", {"name": v})
	frappe.db.delete("DMS Document File", {"name": df.name})
	if df.file_doc and frappe.db.exists("File", df.file_doc):
		frappe.delete_doc("File", df.file_doc, ignore_permissions=True)
	latest = frappe.get_all("DMS Document File", filters={"document": doc.name}, order_by="creation desc", limit=1, pluck="name")
	if latest:
		ldf = frappe.get_doc("DMS Document File", latest[0])
		ldf.db_set("is_latest", 1)
		doc.db_set(
			{
				"latest_file": ldf.name,
				"file_name": ldf.filename,
				"file_url": ldf.file,
				"mimetype": ldf.mimetype,
				"file_size": ldf.size,
				"page_count": ldf.page_count,
				"checksum": ldf.checksum,
				"content": ldf.content,
			}
		)
	if not frappe.db.exists("DMS Document Version", {"document": doc.name, "active": 1}):
		last = frappe.get_all("DMS Document Version", filters={"document": doc.name}, order_by="version_number desc", limit=1, pluck="name")
		if last:
			frappe.db.set_value("DMS Document Version", last[0], "active", 1)
	doc.add_comment("Info", _("File {0} deleted").format(df.filename))
	return True


@frappe.whitelist()
def download_version_pdf(version):
	from edms.utils.files import export_version_pdf

	v = frappe.get_doc("DMS Document Version", version)
	doc = _doc(v.document)
	frappe.local.response.filename = f"{doc.label} - v{v.version_number}.pdf"
	frappe.local.response.filecontent = export_version_pdf(v)
	frappe.local.response.type = "download"


@frappe.whitelist()
def download_documents(documents):
	from edms.utils.files import build_zip

	names = _json(documents, [])
	for name in names:
		_doc(name)
	frappe.local.response.filename = f"documents-{now_datetime().strftime('%Y%m%d-%H%M%S')}.zip"
	frappe.local.response.filecontent = build_zip(names)
	frappe.local.response.type = "download"


@frappe.whitelist()
def run_text_extraction(document):
	doc = _doc(document, "write")
	if not doc.latest_file:
		frappe.throw(_("This document has no file"))
	doc.db_set("ocr_status", "Pending")
	frappe.enqueue("edms.utils.content.extract_document_file", queue="long", document_file=doc.latest_file, enqueue_after_commit=True)
	return True


@frappe.whitelist()
def capture_signature(document, signature, text=None, internal_name=None):
	_doc(document)
	sig = frappe.get_doc(
		{
			"doctype": "DMS Signature Capture",
			"document": document,
			"signature": signature,
			"text": text,
			"internal_name": internal_name,
			"signed_by": frappe.session.user,
			"signed_on": now_datetime(),
		}
	).insert()
	return sig.name


# ---------------------------------------------------------------- cabinets / indexes
@frappe.whitelist()
def get_cabinet_documents(cabinet, include_children=0):
	cabinets = [cabinet]
	if cint(include_children):
		lft, rgt = frappe.db.get_value("DMS Cabinet", cabinet, ["lft", "rgt"])
		cabinets = frappe.get_all("DMS Cabinet", filters={"lft": (">=", lft), "rgt": ("<=", rgt)}, pluck="name")
	names = frappe.get_all("DMS Document Cabinet", filters={"cabinet": ("in", cabinets), "parenttype": DOC}, pluck="parent")
	if not names:
		return []
	return frappe.get_list(
		DOC,
		filters={"name": ("in", names), "status": "Active"},
		fields=["name", "label", "document_type", "mimetype", "creation", "file_name"],
		order_by="label asc",
		limit_page_length=500,
	)


@frappe.whitelist()
def rebuild_index(template=None):
	if not ({"DMS Manager", "System Manager"} & set(frappe.get_roles())):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	if template:
		frappe.enqueue("edms.utils.indexing.rebuild_template", queue="long", template=template, timeout=3600)
	else:
		frappe.enqueue("edms.utils.indexing.rebuild_all", queue="long", timeout=3600)
	return True


@frappe.whitelist()
def get_index_browser(node=None):
	"""Children nodes + linked documents of an index node (root = list of index roots)."""
	if not node:
		children = frappe.get_all(
			"DMS Index Node",
			filters={"template_level": 0},
			fields=["name", "node_value", "document_count", "index_template"],
			order_by="node_value asc",
		)
		return {"node": None, "path": [], "children": children, "documents": []}
	n = frappe.get_doc("DMS Index Node", node)
	children = frappe.get_all(
		"DMS Index Node",
		filters={"parent_dms_index_node": node},
		fields=["name", "node_value", "document_count"],
		order_by="node_value asc",
	)
	for c in children:
		c["total"] = frappe.db.sql(
			"""select count(distinct d.document) from `tabDMS Index Node Document` d join `tabDMS Index Node` x
			on x.name=d.parent where x.lft>=(select lft from `tabDMS Index Node` where name=%(n)s)
			and x.rgt<=(select rgt from `tabDMS Index Node` where name=%(n)s)""",
			{"n": c.name},
		)[0][0]
	path = frappe.db.sql(
		"select name, node_value from `tabDMS Index Node` where lft<=%s and rgt>=%s order by lft", (n.lft, n.rgt), as_dict=True
	)
	docs = []
	names = [d.document for d in n.documents]
	if names:
		docs = frappe.get_list(
			DOC,
			filters={"name": ("in", names), "status": "Active"},
			fields=["name", "label", "document_type", "mimetype", "creation"],
			order_by="label asc",
		)
	return {"node": n.name, "path": path, "children": children, "documents": docs}
