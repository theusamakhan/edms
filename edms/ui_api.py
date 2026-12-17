"""API for the full screen Documents app (/app/dms)."""

import io
import json
import os

import frappe
from frappe import _
from frappe.utils import cint, escape_html, get_datetime

from edms.api import DOC, _doc, _json

LIST_FIELDS = [
	"name",
	"label",
	"document_type",
	"page_count",
	"creation",
	"modified",
	"mimetype",
	"status",
	"file_name",
	"latest_file",
	"checked_out",
	"file_size",
]


def _is_manager():
	return bool({"DMS Manager", "System Manager"} & set(frappe.get_roles()))


@frappe.whitelist()
def get_boot():
	s = frappe.get_cached_doc("DMS Settings")
	return {
		"brand_name": s.get("brand_name") or _("Document Management"),
		"brand_logo": s.get("brand_logo") or "/assets/edms/images/edms-logo.svg",
		"footer_text": s.get("footer_text") or "",
		"is_manager": _is_manager(),
		"can_create": frappe.has_permission(DOC, "create"),
		"user": frappe.session.user,
		"full_name": frappe.utils.get_fullname(frappe.session.user),
		"document_types": frappe.get_all("DMS Document Type", filters={"enabled": 1}, pluck="name", order_by="label asc"),
		"tags": frappe.get_all("DMS Tag", fields=["name", "color"], order_by="name asc"),
	}


# ---------------------------------------------------------------- lists
@frappe.whitelist()
def list_documents(
	view="all",
	cabinet=None,
	tag=None,
	document_type=None,
	index_node=None,
	search=None,
	filter_text=None,
	sort="creation desc",
	page=1,
	page_length=30,
):
	page, page_length = max(cint(page), 1), min(cint(page_length) or 30, 200)
	filters = {"status": "Trashed" if view == "trash" else "Active"}
	names = None
	order_by = sort if sort in _SORTS else "creation desc"
	user = frappe.session.user

	def restrict(new):
		nonlocal names
		new = set(new)
		names = new if names is None else names & new

	if view == "accessed":
		rows = frappe.db.sql(
			"""select reference_name, max(creation) c from `tabView Log` where reference_doctype=%s
			and viewed_by=%s group by reference_name order by c desc limit 500""",
			(DOC, user),
		)
		restrict(r[0] for r in rows)
		order_by = "modified desc"
	elif view == "favorites":
		restrict(frappe.get_all("DMS Favorite", filters={"user": user}, pluck="document"))
	elif view == "duplicates":
		restrict(
			frappe.db.sql_list(
				"""select name from `tabDMS Document` where ifnull(checksum,'')!='' and checksum in
				(select checksum from `tabDMS Document` where ifnull(checksum,'')!='' group by checksum having count(*)>1)"""
			)
		)
		order_by = "checksum asc"
	elif view == "checkouts":
		filters["checked_out"] = 1
	if cabinet:
		restrict(frappe.get_all("DMS Document Cabinet", filters={"cabinet": cabinet, "parenttype": DOC}, pluck="parent"))
	if tag:
		restrict(frappe.get_all("DMS Document Tag", filters={"tag": tag, "parenttype": DOC}, pluck="parent"))
	if index_node:
		restrict(frappe.get_all("DMS Index Node Document", filters={"parent": index_node}, pluck="document"))
	if document_type:
		filters["document_type"] = document_type
	from edms.api import search_names

	for text in (search, filter_text):
		found = search_names(text)
		if found is not None:
			restrict(found)
	if names is not None:
		if not names:
			return {"total": 0, "documents": [], "page": page, "page_length": page_length}
		filters["name"] = ("in", list(names))

	total = len(frappe.get_list(DOC, filters=filters, pluck="name", limit_page_length=0))
	docs = frappe.get_list(
		DOC,
		filters=filters,
		fields=LIST_FIELDS,
		order_by=order_by,
		start=(page - 1) * page_length,
		limit_page_length=page_length,
	)
	_decorate(docs)
	return {"total": total, "documents": docs, "page": page, "page_length": page_length}


_SORTS = {
	"creation desc",
	"creation asc",
	"label asc",
	"label desc",
	"modified desc",
	"modified asc",
	"document_type asc",
	"checksum asc",
}


def _decorate(docs):
	if not docs:
		return
	names = [d.name for d in docs]
	meta, cabs, tags = {}, {}, {}
	for r in frappe.get_all(
		"DMS Document Metadata",
		filters={"parent": ("in", names), "parenttype": DOC},
		fields=["parent", "metadata_label", "value"],
		order_by="idx asc",
	):
		meta.setdefault(r.parent, []).append({"label": r.metadata_label, "value": r.value})
	for r in frappe.get_all("DMS Document Cabinet", filters={"parent": ("in", names), "parenttype": DOC}, fields=["parent", "cabinet"]):
		cabs.setdefault(r.parent, []).append(r.cabinet)
	tag_colors = dict(frappe.get_all("DMS Tag", fields=["name", "color"], as_list=True))
	for r in frappe.get_all("DMS Document Tag", filters={"parent": ("in", names), "parenttype": DOC}, fields=["parent", "tag"]):
		tags.setdefault(r.parent, []).append({"tag": r.tag, "color": tag_colors.get(r.tag) or "#F16021"})
	for d in docs:
		d["metadata"] = meta.get(d.name, [])
		d["cabinets"] = cabs.get(d.name, [])
		d["tags"] = tags.get(d.name, [])
		d["thumbnail"] = _thumb_url(d) if d.latest_file else None


def _thumb_url(d):
	mt = d.get("mimetype") or ""
	if mt == "application/pdf" or mt.startswith("image/"):
		return f"/api/method/edms.ui_api.thumbnail?document_file={d.latest_file}"
	return None


# ---------------------------------------------------------------- thumbnails
@frappe.whitelist()
def thumbnail(document_file, width=300, page=1):
	from edms.utils.files import get_file_content

	df = frappe.get_doc("DMS Document File", document_file)
	_doc(df.document)
	width = min(max(cint(width) or 300, 50), 1200)
	page = max(cint(page), 1)
	folder = frappe.get_site_path("private", "edms_thumbs")
	os.makedirs(folder, exist_ok=True)
	path = os.path.join(folder, f"{df.name}-{page}-{width}.png")
	if not os.path.exists(path):
		data = _render_thumbnail(get_file_content(df), df.mimetype or "", width, page)
		if not data:
			frappe.throw(_("No preview"), frappe.DoesNotExistError)
		with open(path, "wb") as f:
			f.write(data)
	with open(path, "rb") as f:
		content = f.read()
	frappe.local.response.filename = os.path.basename(path)
	frappe.local.response.filecontent = content
	frappe.local.response.type = "download"
	frappe.local.response.display_content_as = "inline"


def _render_thumbnail(content, mimetype, width, page=1):
	from PIL import Image

	img = None
	if mimetype == "application/pdf":
		try:
			import pypdfium2 as pdfium

			pdf = pdfium.PdfDocument(content)
			p = pdf[min(page, len(pdf)) - 1]
			img = p.render(scale=max(width / p.get_width(), 0.2)).to_pil()
		except Exception:
			img = _pdftoppm(content, width, page)
	elif mimetype.startswith("image/"):
		img = Image.open(io.BytesIO(content))
		try:
			img.seek(page - 1)
		except Exception:
			pass
	if img is None:
		return None
	img = img.convert("RGB")
	img.thumbnail((width, width * 2))
	buf = io.BytesIO()
	img.save(buf, format="PNG", optimize=True)
	return buf.getvalue()


def _pdftoppm(content, width, page):
	import shutil
	import subprocess
	import tempfile

	from PIL import Image

	if not shutil.which("pdftoppm"):
		return None
	with tempfile.TemporaryDirectory() as tmp:
		src = os.path.join(tmp, "in.pdf")
		with open(src, "wb") as f:
			f.write(content)
		subprocess.run(
			["pdftoppm", "-f", str(page), "-l", str(page), "-scale-to", str(width), "-png", src, os.path.join(tmp, "p")],
			check=False,
			timeout=120,
		)
		for name in os.listdir(tmp):
			if name.endswith(".png"):
				return Image.open(os.path.join(tmp, name)).copy()
	return None


# ---------------------------------------------------------------- document view
@frappe.whitelist()
def get_document_view(document):
	from edms.api import get_document_panel
	from edms.utils.metadata import get_lookup_options

	doc = _doc(document)
	d = doc.as_dict(no_default_fields=False)
	d.pop("content", None)
	d["metadata"] = [
		{
			"name": m.name,
			"metadata_type": m.metadata_type,
			"label": m.metadata_label or m.metadata_type,
			"value": m.value,
			"required": m.required,
			"options": get_lookup_options(m.metadata_type, doc),
			"validation": frappe.get_cached_value("DMS Metadata Type", m.metadata_type, "validation"),
		}
		for m in doc.metadata
	]
	d["cabinets"] = [c.cabinet for c in doc.cabinets]
	tag_colors = dict(frappe.get_all("DMS Tag", fields=["name", "color"], as_list=True))
	d["tags"] = [{"tag": t.tag, "color": tag_colors.get(t.tag) or "#F16021"} for t in doc.tags]
	d["owner_name"] = frappe.utils.get_fullname(doc.owner)
	d["has_content"] = bool(doc.content)
	panel = get_document_panel(document)
	return {"doc": d, "panel": panel}


@frappe.whitelist()
def get_document_content(document):
	doc = _doc(document)
	return {"content": doc.content or "", "ocr_status": doc.ocr_status, "can_write": doc.has_permission("write")}


@frappe.whitelist()
def save_document_content(document, content):
	doc = _doc(document, "write")
	doc.content = content
	doc.save()
	return True


@frappe.whitelist()
def update_document(document, values):
	values = _json(values, {})
	doc = _doc(document, "write")
	for key in ("label", "description", "language", "document_type"):
		if key in values:
			doc.set(key, values[key])
	if "metadata" in values:
		by_type = {m.metadata_type: m for m in doc.metadata}
		for key, val in (values["metadata"] or {}).items():
			if key in by_type:
				by_type[key].value = val
			else:
				doc.append("metadata", {"metadata_type": key, "value": val})
	if "cabinets" in values:
		doc.set("cabinets", [{"cabinet": c} for c in values["cabinets"] or []])
	if "tags" in values:
		doc.set("tags", [{"tag": t} for t in values["tags"] or []])
	doc.save()
	return doc.name


@frappe.whitelist()
def get_comments(document):
	_doc(document)
	return frappe.get_all(
		"Comment",
		filters={"reference_doctype": DOC, "reference_name": document, "comment_type": "Comment"},
		fields=["name", "content", "owner", "comment_by", "creation"],
		order_by="creation desc",
	)


@frappe.whitelist()
def add_comment(document, text):
	doc = _doc(document)
	c = doc.add_comment("Comment", escape_html(text).replace("\n", "<br>"))
	return c.name


@frappe.whitelist()
def get_events(document):
	_doc(document)
	events = []
	for v in frappe.get_all(
		"Version",
		filters={"ref_doctype": DOC, "docname": document},
		fields=["owner", "creation", "data"],
		order_by="creation desc",
		limit=100,
	):
		try:
			data = json.loads(v.data or "{}")
		except Exception:
			data = {}
		changes = [f"{c[0]}: {c[1] or '—'} → {c[2] or '—'}" for c in data.get("changed", [])]
		for key in ("added", "removed"):
			for row in data.get(key, []):
				changes.append(f"{key} {row[0]}")
		events.append({"timestamp": v.creation, "user": v.owner, "event": _("Document edited"), "details": "; ".join(changes)})
	for c in frappe.get_all(
		"Comment",
		filters={"reference_doctype": DOC, "reference_name": document, "comment_type": ("in", ["Info", "Workflow", "Created", "Attachment"])},
		fields=["owner", "creation", "content", "comment_type"],
		order_by="creation desc",
		limit=100,
	):
		events.append({"timestamp": c.creation, "user": c.owner, "event": c.comment_type, "details": frappe.utils.strip_html(c.content or "")})
	for v in frappe.get_all(
		"View Log",
		filters={"reference_doctype": DOC, "reference_name": document},
		fields=["viewed_by", "creation"],
		order_by="creation desc",
		limit=30,
	):
		events.append({"timestamp": v.creation, "user": v.viewed_by, "event": _("Viewed"), "details": ""})
	created = frappe.db.get_value(DOC, document, ["owner", "creation"], as_dict=True)
	events.append({"timestamp": created.creation, "user": created.owner, "event": _("Document created"), "details": ""})
	events.sort(key=lambda e: get_datetime(e["timestamp"]), reverse=True)
	return events


@frappe.whitelist()
def log_view(document):
	"""Record a view (the SPA does not open the standard form, which normally does this)."""
	_doc(document)
	frappe.get_doc(
		{"doctype": "View Log", "reference_doctype": DOC, "reference_name": document, "viewed_by": frappe.session.user}
	).insert(ignore_permissions=True)
	return True


# ---------------------------------------------------------------- cabinets / tags / checkouts
def _cabinet_counts():
	return dict(
		frappe.db.sql(
			"select cabinet, count(distinct parent) from `tabDMS Document Cabinet` c join `tabDMS Document` d on d.name=c.parent "
			"where c.parenttype='DMS Document' and d.status='Active' group by cabinet"
		)
	)


def _recursive_count(cabinet):
	"""Active documents in a cabinet and all of its sub-cabinets."""
	lft, rgt = frappe.db.get_value("DMS Cabinet", cabinet, ["lft", "rgt"])
	return frappe.db.sql(
		"""select count(distinct c.parent) from `tabDMS Document Cabinet` c
		join `tabDMS Cabinet` k on k.name=c.cabinet join `tabDMS Document` d on d.name=c.parent
		where c.parenttype='DMS Document' and d.status='Active' and k.lft>=%s and k.rgt<=%s""",
		(lft, rgt),
	)[0][0]


@frappe.whitelist()
def get_cabinets(parent=None):
	counts = _cabinet_counts()
	rows = frappe.get_list(
		"DMS Cabinet",
		filters={"parent_dms_cabinet": parent} if parent else {"parent_dms_cabinet": ("is", "not set")},
		fields=["name", "cabinet_name", "full_path", "parent_dms_cabinet", "description"],
		order_by="cabinet_name asc",
	)
	for r in rows:
		r["document_count"] = _recursive_count(r.name)
		r["direct_count"] = counts.get(r.name, 0)
		r["children"] = frappe.db.count("DMS Cabinet", {"parent_dms_cabinet": r.name})
	path = []
	if parent:
		lft, rgt = frappe.db.get_value("DMS Cabinet", parent, ["lft", "rgt"])
		path = frappe.get_all(
			"DMS Cabinet", filters={"lft": ("<=", lft), "rgt": (">=", rgt)}, fields=["name", "cabinet_name"], order_by="lft asc"
		)
	return {"cabinets": rows, "path": path, "can_create": frappe.has_permission("DMS Cabinet", "create")}


@frappe.whitelist()
def get_cabinet_tree():
	counts = _cabinet_counts()
	rows = frappe.get_list(
		"DMS Cabinet", fields=["name", "cabinet_name", "parent_dms_cabinet", "full_path"], order_by="lft asc", limit_page_length=0
	)
	for r in rows:
		r["document_count"] = counts.get(r.name, 0)
	return rows


@frappe.whitelist()
def create_cabinet(label, parent=None):
	doc = frappe.get_doc({"doctype": "DMS Cabinet", "cabinet_name": label, "parent_dms_cabinet": parent or None, "is_group": 1})
	doc.insert()
	return doc.name


@frappe.whitelist()
def delete_cabinet(cabinet):
	if frappe.db.exists("DMS Cabinet", {"parent_dms_cabinet": cabinet}):
		frappe.throw(_("Delete the sub-cabinets first"))
	frappe.db.delete("DMS Document Cabinet", {"cabinet": cabinet})
	frappe.delete_doc("DMS Cabinet", cabinet)
	return True


@frappe.whitelist()
def get_tags():
	counts = dict(
		frappe.db.sql(
			"select tag, count(distinct parent) from `tabDMS Document Tag` t join `tabDMS Document` d on d.name=t.parent "
			"where t.parenttype='DMS Document' and d.status='Active' group by tag"
		)
	)
	rows = frappe.get_list("DMS Tag", fields=["name", "color", "description"], order_by="name asc")
	for r in rows:
		r["document_count"] = counts.get(r.name, 0)
	return {"tags": rows, "can_create": frappe.has_permission("DMS Tag", "create")}


@frappe.whitelist()
def create_tag(label, color=None):
	doc = frappe.get_doc({"doctype": "DMS Tag", "tag_name": label, "color": color or "#F16021"})
	doc.insert()
	return doc.name


@frappe.whitelist()
def get_checkouts():
	return frappe.get_list(
		"DMS Checkout",
		filters={"status": "Active"},
		fields=["name", "document", "user", "checkout_on", "expiration", "block_new_file"],
		order_by="checkout_on desc",
	)


@frappe.whitelist()
def get_document_types():
	counts = dict(
		frappe.db.sql("select document_type, count(*) from `tabDMS Document` where status='Active' group by document_type")
	)
	rows = frappe.get_list("DMS Document Type", fields=["name", "label", "enabled"], order_by="label asc")
	for r in rows:
		r["document_count"] = counts.get(r.name, 0)
	return rows


# ---------------------------------------------------------------- file serving
INLINE_TYPES = ("application/pdf", "text/plain", "image/png", "image/jpeg", "image/gif", "image/webp", "image/bmp")


def _serve(document_file, inline):
	from edms.utils.files import get_file_content

	df = frappe.get_doc("DMS Document File", document_file)
	_doc(df.document)
	mimetype = df.mimetype or ""
	frappe.local.response.filename = df.filename or df.name
	frappe.local.response.filecontent = get_file_content(df)
	frappe.local.response.type = "download"
	# never render HTML/SVG etc. inline (XSS); only safe types
	frappe.local.response.display_content_as = "inline" if inline and mimetype in INLINE_TYPES else "attachment"


@frappe.whitelist()
def file_inline(document_file):
	_serve(document_file, True)


@frappe.whitelist()
def file_download(document_file):
	_serve(document_file, False)
