"""Document creation, new files, versions, archives and exports."""

import hashlib
import io
import json
import mimetypes
import os
import uuid
import zipfile

import frappe
from frappe import _
from frappe.utils import cint, now_datetime

ARCHIVE_EXTENSIONS = (".zip",)


# ---------------------------------------------------------------- helpers
def sha256(content):
	return hashlib.sha256(content).hexdigest()


def guess_mimetype(filename, content=None):
	if content and content[:5] == b"%PDF-":
		return "application/pdf"
	mt = mimetypes.guess_type(filename or "")[0]
	if not mt and filename:
		ext = os.path.splitext(filename)[1].lower()
		mt = {".msg": "application/vnd.ms-outlook", ".eml": "message/rfc822"}.get(ext)
	return mt or "application/octet-stream"


def count_pages(content, mimetype):
	try:
		if mimetype == "application/pdf":
			from pypdf import PdfReader

			return len(PdfReader(io.BytesIO(content)).pages) or 1
		if mimetype and mimetype.startswith("image/"):
			from PIL import Image

			with Image.open(io.BytesIO(content)) as img:
				return getattr(img, "n_frames", 1) or 1
	except Exception:
		pass
	return 1


def stored_filename(document_type, filename):
	generator = (
		frappe.db.get_value("DMS Document Type", document_type, "filename_generator") if document_type else None
	) or "Original"
	ext = os.path.splitext(filename)[1]
	if generator == "UUID":
		return uuid.uuid4().hex + ext
	if generator == "UUID + Original":
		return f"{uuid.uuid4().hex[:8]}-{filename}"
	return filename


def is_archive(filename):
	return (filename or "").lower().endswith(ARCHIVE_EXTENSIONS)


def expand_archive(content):
	"""Yield (filename, bytes) for every file in a zip archive."""
	with zipfile.ZipFile(io.BytesIO(content)) as zf:
		for info in zf.infolist():
			if info.is_dir():
				continue
			name = os.path.basename(info.filename)
			if not name or name.startswith(".") or info.filename.startswith("__MACOSX"):
				continue
			yield name, zf.read(info)


def _bytes(content):
	if isinstance(content, str):
		return content.encode("utf-8")
	return content


def get_file_content(document_file):
	"""Bytes of a DMS Document File."""
	if isinstance(document_file, str):
		document_file = frappe.get_doc("DMS Document File", document_file)
	if document_file.file_doc and frappe.db.exists("File", document_file.file_doc):
		return _bytes(frappe.get_doc("File", document_file.file_doc).get_content())
	file_name = frappe.db.get_value("File", {"file_url": document_file.file}, "name")
	if file_name:
		return _bytes(frappe.get_doc("File", file_name).get_content())
	frappe.throw(_("File for {0} not found").format(document_file.name))


# ---------------------------------------------------------------- create
def create_documents(
	files,
	document_type=None,
	label=None,
	description=None,
	language=None,
	metadata=None,
	cabinets=None,
	tags=None,
	uncompress=False,
	comment=None,
):
	"""Create one DMS Document per file. files = [(filename, bytes)]. Returns list of documents."""
	expanded = []
	for filename, content in files:
		if uncompress and is_archive(filename):
			expanded.extend(expand_archive(content))
		else:
			expanded.append((filename, content))

	docs = []
	for filename, content in expanded:
		doc_label = label if (label and len(expanded) == 1) else filename
		docs.append(
			create_document(
				filename,
				content,
				document_type=document_type,
				label=doc_label,
				description=description,
				language=language,
				metadata=metadata,
				cabinets=cabinets,
				tags=tags,
				comment=comment,
			)
		)
	return docs


def create_document(
	filename,
	content,
	document_type=None,
	label=None,
	description=None,
	language=None,
	metadata=None,
	cabinets=None,
	tags=None,
	comment=None,
	external_id=None,
	ignore_permissions=False,
	creation=None,
):
	document_type = document_type or frappe.db.get_single_value("DMS Settings", "default_document_type")
	if not document_type:
		frappe.throw(_("Please select a Document Type"))

	doc = frappe.new_doc("DMS Document")
	doc.label = label or filename
	doc.document_type = document_type
	doc.description = description
	doc.language = language or "eng"
	doc.external_id = external_id
	if isinstance(metadata, str):
		metadata = json.loads(metadata or "{}")
	for key, value in (metadata or {}).items():
		doc.append("metadata", {"metadata_type": key, "value": value})
	for cabinet in cabinets or []:
		doc.append("cabinets", {"cabinet": cabinet})
	for tag in tags or []:
		doc.append("tags", {"tag": tag})
	doc.flags.ignore_permissions = ignore_permissions
	doc.insert()
	if creation:
		frappe.db.set_value("DMS Document", doc.name, "creation", creation, update_modified=False)
		doc.creation = creation

	if content is not None:
		add_file(doc, filename, content, action="Replace", comment=comment, external_id=None)
	return doc


def add_file(doc, filename, content=None, action="Replace", comment=None, file_doc=None, external_id=None):
	"""Add a new file to a document, create a version and queue text extraction."""
	if isinstance(doc, str):
		doc = frappe.get_doc("DMS Document", doc)
	action = (action or "Replace").title()
	if action not in ("Replace", "Append", "Keep"):
		action = "Replace"

	if doc.checked_out and doc.block_new_file and doc.checked_out_by != frappe.session.user:
		frappe.throw(
			_("Document is checked out by {0}. New files are blocked until it is checked in.").format(
				doc.checked_out_by
			),
			title=_("Checked out"),
		)

	if file_doc is None:
		file_doc = frappe.get_doc(
			{
				"doctype": "File",
				"file_name": stored_filename(doc.document_type, filename),
				"attached_to_doctype": "DMS Document",
				"attached_to_name": doc.name,
				"is_private": 1,
				"content": content,
			}
		)
		file_doc.flags.edms_handled = True
		file_doc.insert(ignore_permissions=True)
	elif content is None:
		content = _bytes(file_doc.get_content())

	mimetype = guess_mimetype(filename, content)
	df = frappe.get_doc(
		{
			"doctype": "DMS Document File",
			"document": doc.name,
			"filename": filename,
			"file": file_doc.file_url,
			"file_doc": file_doc.name,
			"action": action,
			"comment": comment,
			"mimetype": mimetype,
			"size": len(content or b""),
			"checksum": sha256(content or b""),
			"page_count": count_pages(content, mimetype),
			"is_latest": 1,
			"external_id": external_id,
		}
	)
	df.insert(ignore_permissions=True)
	frappe.db.sql(
		"update `tabDMS Document File` set is_latest=0 where document=%s and name!=%s", (doc.name, df.name)
	)

	if action != "Keep":
		create_version(doc.name, df, action)

	auto_ocr = cint(frappe.db.get_value("DMS Document Type", doc.document_type, "auto_ocr"))
	extraction = cint(frappe.db.get_single_value("DMS Settings", "enable_text_extraction"))
	doc.db_set(
		{
			"latest_file": df.name,
			"file_name": filename,
			"file_url": file_doc.file_url,
			"mimetype": mimetype,
			"file_size": df.size,
			"page_count": df.page_count,
			"checksum": df.checksum,
			"is_stub": 0,
			"ocr_status": "Pending" if (auto_ocr and extraction) else "",
		}
	)
	doc.add_comment("Info", _("New file {0} added ({1})").format(frappe.bold(filename), _(action)))

	if auto_ocr and extraction:
		frappe.enqueue(
			"edms.utils.content.extract_document_file",
			queue="long",
			document_file=df.name,
			enqueue_after_commit=True,
		)
	return df


def create_version(document, document_file, action="Replace", comment=None):
	prev = frappe.db.get_value("DMS Document Version", {"document": document, "active": 1}, "name")
	pages = []
	if action == "Append" and prev:
		pages = [(p.document_file, p.page_number) for p in frappe.get_doc("DMS Document Version", prev).pages]
	pages += [(document_file.name, i) for i in range(1, cint(document_file.page_count or 1) + 1)]

	number = (
		frappe.db.sql("select max(version_number) from `tabDMS Document Version` where document=%s", document)[
			0
		][0]
		or 0
	)
	version = frappe.get_doc(
		{
			"doctype": "DMS Document Version",
			"document": document,
			"version_number": number + 1,
			"active": 1,
			"comment": comment or document_file.comment,
			"page_count": len(pages),
			"pages": [{"document_file": f, "page_number": n} for f, n in pages],
		}
	)
	version.insert(ignore_permissions=True)
	frappe.db.sql(
		"update `tabDMS Document Version` set active=0 where document=%s and name!=%s", (document, version.name)
	)
	return version


# ---------------------------------------------------------------- export
def export_version_pdf(version):
	"""Compose the pages of a version into one PDF (PDF and image pages are supported)."""
	from pypdf import PdfReader, PdfWriter

	if isinstance(version, str):
		version = frappe.get_doc("DMS Document Version", version)

	writer = PdfWriter()
	readers = {}
	for page in version.pages:
		df = frappe.get_cached_doc("DMS Document File", page.document_file)
		if df.name not in readers:
			content = get_file_content(df)
			if df.mimetype == "application/pdf":
				readers[df.name] = ("pdf", PdfReader(io.BytesIO(content)))
			elif (df.mimetype or "").startswith("image/"):
				readers[df.name] = ("image", content)
			else:
				readers[df.name] = ("other", None)
		kind, obj = readers[df.name]
		if kind == "pdf":
			idx = cint(page.page_number) - 1
			if 0 <= idx < len(obj.pages):
				writer.add_page(obj.pages[idx])
		elif kind == "image":
			writer.add_page(_image_page(obj, cint(page.page_number) - 1))

	if not len(writer.pages):
		frappe.throw(_("This version has no PDF or image pages that can be exported"))
	out = io.BytesIO()
	writer.write(out)
	return out.getvalue()


def _image_page(content, frame=0):
	from PIL import Image
	from pypdf import PdfReader

	with Image.open(io.BytesIO(content)) as img:
		try:
			img.seek(frame)
		except Exception:
			pass
		buf = io.BytesIO()
		img.convert("RGB").save(buf, format="PDF")
	return PdfReader(io.BytesIO(buf.getvalue())).pages[0]


def build_zip(document_names):
	"""Zip with the latest file of each document."""
	buf = io.BytesIO()
	used = set()
	with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
		for name in document_names:
			doc = frappe.get_doc("DMS Document", name)
			if not doc.latest_file:
				continue
			fname = doc.file_name or doc.name
			if fname in used:
				base, ext = os.path.splitext(fname)
				fname = f"{base} ({doc.name}){ext}"
			used.add(fname)
			zf.writestr(fname, get_file_content(doc.latest_file))
	return buf.getvalue()


def now():
	return now_datetime()
