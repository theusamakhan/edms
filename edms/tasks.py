"""Scheduled jobs: sources, retention (trash/delete), checkout expiry, stubs, workflow escalations."""

import fnmatch
import os
import shutil

import frappe
from frappe.utils import add_to_date, cint, get_datetime, now_datetime

DOC = "DMS Document"


def _period_ago(amount, unit):
	unit = unit or "days"
	amount = cint(amount)
	if unit in ("months", "years"):
		from dateutil.relativedelta import relativedelta

		return now_datetime() - relativedelta(**{unit: amount})
	return add_to_date(now_datetime(), **{unit: -amount})


# ---------------------------------------------------------------- retention
def apply_retention_policies():
	for dt in frappe.get_all(
		"DMS Document Type",
		fields=["name", "trash_time_period", "trash_time_unit", "delete_time_period", "delete_time_unit"],
	):
		if cint(dt.trash_time_period) and dt.trash_time_unit:
			cutoff = _period_ago(dt.trash_time_period, dt.trash_time_unit)
			for name in frappe.get_all(
				DOC, filters={"document_type": dt.name, "status": "Active", "creation": ("<", cutoff)}, pluck="name"
			):
				try:
					frappe.get_doc(DOC, name).trash()
					frappe.db.commit()
				except Exception:
					frappe.db.rollback()
					frappe.log_error(title=f"EDMS auto-trash failed: {name}")
		if cint(dt.delete_time_period) and dt.delete_time_unit:
			cutoff = _period_ago(dt.delete_time_period, dt.delete_time_unit)
			for name in frappe.get_all(
				DOC, filters={"document_type": dt.name, "status": "Trashed", "trashed_on": ("<", cutoff)}, pluck="name"
			):
				try:
					frappe.delete_doc(DOC, name, ignore_permissions=True)
					frappe.db.commit()
				except Exception:
					frappe.db.rollback()
					frappe.log_error(title=f"EDMS auto-delete failed: {name}")


def prune_document_stubs():
	for dt in frappe.get_all(
		"DMS Document Type", filters={"stub_pruning_enabled": 1}, fields=["name", "stub_expiration_interval"]
	):
		cutoff = add_to_date(now_datetime(), seconds=-(cint(dt.stub_expiration_interval) or 86400))
		for name in frappe.get_all(
			DOC, filters={"document_type": dt.name, "is_stub": 1, "creation": ("<", cutoff)}, pluck="name"
		):
			if frappe.db.exists("DMS Document File", {"document": name}):
				frappe.db.set_value(DOC, name, "is_stub", 0, update_modified=False)
				continue
			frappe.delete_doc(DOC, name, ignore_permissions=True, force=True)
	frappe.db.commit()


# ---------------------------------------------------------------- checkouts
def expire_checkouts():
	from edms.api import release_checkout

	for row in frappe.get_all(
		"DMS Checkout", filters={"status": "Active", "expiration": ("<", now_datetime())}, fields=["name", "document"]
	):
		doc = frappe.get_doc(DOC, row.document)
		release_checkout(doc, status="Expired")
	frappe.db.commit()


# ---------------------------------------------------------------- workflows
def process_workflow_escalations():
	from edms.utils.workflows import process_escalations

	process_escalations()


# ---------------------------------------------------------------- sources
def _source_kwargs(source):
	return dict(
		document_type=source.document_type,
		cabinets=[source.cabinet] if source.cabinet else None,
		tags=[source.tag] if source.tag else None,
	)


def poll_watch_folders():
	from edms.utils.files import create_documents

	for name in frappe.get_all("DMS Source", filters={"enabled": 1, "source_type": "Watch Folder"}, pluck="name"):
		source = frappe.get_doc("DMS Source", name)
		folder = source.folder_path
		error = None
		try:
			if not folder or not os.path.isdir(folder):
				raise FileNotFoundError(f"Folder not found: {folder}")
			pattern = source.file_pattern or "*"
			paths = []
			if cint(source.include_subdirectories):
				for root, dirs, files in os.walk(folder):
					dirs[:] = [d for d in dirs if d != "processed"]
					paths += [os.path.join(root, f) for f in files if fnmatch.fnmatch(f, pattern)]
			else:
				paths = [
					os.path.join(folder, f)
					for f in os.listdir(folder)
					if os.path.isfile(os.path.join(folder, f)) and fnmatch.fnmatch(f, pattern)
				]
			for path in sorted(paths)[:200]:
				with open(path, "rb") as fh:
					content = fh.read()
				create_documents(
					[(os.path.basename(path), content)],
					uncompress=source.uncompress == "Always",
					**_source_kwargs(source),
				)
				frappe.db.commit()
				if cint(source.delete_after_upload):
					os.remove(path)
				else:
					dest = os.path.join(folder, "processed")
					os.makedirs(dest, exist_ok=True)
					shutil.move(path, os.path.join(dest, os.path.basename(path)))
		except Exception as e:
			frappe.db.rollback()
			error = str(e)
			frappe.log_error(title=f"EDMS watch folder {name} failed")
		frappe.db.set_value("DMS Source", name, {"last_run": now_datetime(), "last_error": error}, update_modified=False)
		frappe.db.commit()


def process_email_source(source, communication):
	from edms.utils.files import create_documents

	source = frappe.get_doc("DMS Source", source)
	comm = frappe.get_doc("Communication", communication)
	files = []
	for f in frappe.get_all(
		"File",
		filters={"attached_to_doctype": "Communication", "attached_to_name": comm.name},
		fields=["name", "file_name"],
	):
		c = frappe.get_doc("File", f.name).get_content()
		files.append((f.file_name, c.encode("utf-8") if isinstance(c, str) else c))
	if cint(source.store_email_body) and not cint(source.attachments_only):
		body = (
			f"<h3>{frappe.utils.escape_html(comm.subject or '')}</h3>"
			f"<p><b>From:</b> {frappe.utils.escape_html(comm.sender or '')}<br><b>Date:</b> {comm.communication_date}</p>"
			f"{comm.content or ''}"
		)
		safe = "".join(c for c in (comm.subject or "email") if c.isalnum() or c in " -_")[:80].strip() or "email"
		files.append((f"{safe}.html", body.encode("utf-8")))
	if not files:
		return
	frappe.set_user("Administrator")
	create_documents(
		files,
		description=f"E-mail from {comm.sender}: {comm.subject}",
		uncompress=source.uncompress == "Always",
		**_source_kwargs(source),
	)
	frappe.db.set_value("DMS Source", source.name, "last_run", now_datetime(), update_modified=False)
