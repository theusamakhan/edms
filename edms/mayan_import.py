"""Import setup and documents from a Mayan EDMS (v4 REST API) server."""

import re

import frappe
from frappe.utils import cint, get_datetime, now_datetime

SINGLE = "DMS Mayan Import"

VALIDATORS = {
	"DateValidator": "Date",
	"DateAndTimeValidator": "Date",
	"TimeValidator": "",
	"IntegerValidator": "Integer",
	"DecimalValidator": "Decimal",
	"EmailValidator": "Email",
	"RegularExpressionValidator": "Regular Expression",
}
PARSERS = {"DateParser": "Date (ISO)", "DateAndTimeParser": "Date (ISO)", "RegularExpressionParser": "Regular Expression Replace"}
DJANGO_DATE = {"Y": "%Y", "y": "%y", "m": "%m", "n": "%m", "d": "%d", "j": "%d", "F": "%B", "M": "%b", "N": "%b",
	"H": "%H", "G": "%H", "i": "%M", "s": "%S", "D": "%a", "l": "%A", "W": "%W"}


class MayanClient:
	def __init__(self, url, username, password):
		import requests

		self.base = url.rstrip("/") + "/api/v4"
		self.session = requests.Session()
		self.session.headers["Accept"] = "application/json"
		r = self.session.post(self.base + "/auth/token/obtain/", json={"username": username, "password": password}, timeout=30)
		r.raise_for_status()
		self.session.headers["Authorization"] = "Token " + r.json()["token"]

	def get(self, path, **params):
		r = self.session.get(path if path.startswith("http") else self.base + path, params=params, timeout=60)
		r.raise_for_status()
		return r.json()

	def all(self, path, limit=0):
		url, out = self.base + path, []
		params = {"page_size": 100}
		while url:
			data = self.get(url, **params)
			params = {}
			out.extend(data.get("results", []))
			if limit and len(out) >= limit:
				return out[:limit]
			url = data.get("next")
		return out

	def download(self, path):
		r = self.session.get(self.base + path, timeout=300, headers={"Accept": "*/*"})
		r.raise_for_status()
		return r.content


class Logger:
	def __init__(self):
		self.lines = []

	def __call__(self, msg):
		self.lines.append(f"{now_datetime().strftime('%H:%M:%S')}  {msg}")
		frappe.db.set_value(SINGLE, None, {"import_log": "\n".join(self.lines[-500:]), "status": msg[:140]})
		frappe.db.commit()
		frappe.publish_realtime("edms_mayan_import", {"message": msg}, user=frappe.session.user)


def translate_template(expr):
	"""Best effort Django -> Jinja conversion of Mayan template expressions."""
	if not expr:
		return expr

	def date_filter(m):
		fmt = "".join(DJANGO_DATE.get(ch, ch) for ch in m.group(2))
		return f"{m.group(1)}|dms_date('{fmt}')"

	expr = re.sub(r"(document\.[\w.]+)\|date:\s*[\"']([^\"']+)[\"']", date_filter, expr)
	expr = expr.replace("document.datetime_created", "document.creation")
	expr = expr.replace("document.document_type.label", "document.document_type")
	expr = re.sub(r"document\.metadata_value_of\.(\w+)", r"document.metadata.\1", expr)
	expr = expr.replace("document.file_latest.filename", "document.file_name")
	return expr


def run_import():
	settings = frappe.get_single(SINGLE)
	log = Logger()
	try:
		client = MayanClient(settings.server_url, settings.username, settings.get_password("password"))
		log(f"Connected to {settings.server_url}")
		if cint(settings.import_setup):
			import_setup(client, log)
		if cint(settings.import_documents):
			import_documents(client, log, cint(settings.document_limit), cint(settings.skip_existing))
		log("Import finished")
	except Exception as e:
		frappe.db.rollback()
		frappe.log_error(title="EDMS Mayan import failed")
		log(f"FAILED: {e}")
	frappe.db.set_value(SINGLE, None, "last_run", now_datetime())
	frappe.db.commit()


# ---------------------------------------------------------------- setup
def import_setup(client, log):
	for mt in client.all("/metadata_types/"):
		if frappe.db.exists("DMS Metadata Type", mt["name"]):
			continue
		frappe.get_doc(
			{
				"doctype": "DMS Metadata Type",
				"metadata_name": mt["name"],
				"label": mt["label"],
				"default_value": translate_template(mt.get("default") or ""),
				"lookup": translate_template(mt.get("lookup") or ""),
				"validation": VALIDATORS.get((mt.get("validation") or "").rsplit(".", 1)[-1], ""),
				"validation_arguments": mt.get("validation_arguments") or "",
				"parser": PARSERS.get((mt.get("parser") or "").rsplit(".", 1)[-1], ""),
				"parser_arguments": mt.get("parser_arguments") or "",
			}
		).insert(ignore_permissions=True)
		log(f"Metadata type {mt['label']}")

	for dt in client.all("/document_types/"):
		meta = client.all(f"/document_types/{dt['id']}/metadata_types/")
		labels = client.all(f"/document_types/{dt['id']}/quick_labels/")
		try:
			auto_ocr = client.get(f"/document_types/{dt['id']}/ocr/settings/").get("auto_ocr", True)
		except Exception:
			auto_ocr = True
		values = {
			"auto_ocr": 1 if auto_ocr else 0,
			"trash_time_period": dt.get("trash_time_period"),
			"trash_time_unit": dt.get("trash_time_unit") or "",
			"delete_time_period": dt.get("delete_time_period"),
			"delete_time_unit": dt.get("delete_time_unit") or "",
			"stub_pruning_enabled": 1 if dt.get("document_stub_pruning_enabled") else 0,
			"stub_expiration_interval": dt.get("document_stub_expiration_interval") or 86400,
		}
		if frappe.db.exists("DMS Document Type", dt["label"]):
			doc = frappe.get_doc("DMS Document Type", dt["label"])
			doc.update(values)
		else:
			doc = frappe.get_doc({"doctype": "DMS Document Type", "label": dt["label"], **values})
		have = {m.metadata_type for m in doc.metadata}
		for m in meta:
			if m["metadata_type"]["name"] not in have:
				doc.append("metadata", {"metadata_type": m["metadata_type"]["name"], "required": 1 if m.get("required") else 0})
		have_l = {q.label for q in doc.quick_labels}
		for q in labels:
			if q.get("label") and q["label"] not in have_l:
				doc.append("quick_labels", {"label": q["label"], "enabled": 1 if q.get("enabled", True) else 0})
		doc.save(ignore_permissions=True)
		log(f"Document type {dt['label']}")

	for tag in client.all("/tags/"):
		if not frappe.db.exists("DMS Tag", tag["label"]):
			frappe.get_doc({"doctype": "DMS Tag", "tag_name": tag["label"], "color": tag.get("color") or "#2490ef"}).insert(
				ignore_permissions=True
			)
			log(f"Tag {tag['label']}")

	cabinets = client.all("/cabinets/")
	for cab in sorted(cabinets, key=lambda c: c["full_path"].count(" / ")):
		if frappe.db.exists("DMS Cabinet", cab["full_path"]):
			continue
		parent = cab["full_path"].rsplit(" / ", 1)[0] if " / " in cab["full_path"] else None
		frappe.get_doc(
			{"doctype": "DMS Cabinet", "cabinet_name": cab["label"], "parent_dms_cabinet": parent, "is_group": 1}
		).insert(ignore_permissions=True)
		log(f"Cabinet {cab['full_path']}")

	for idx in client.all("/index_templates/"):
		if frappe.db.exists("DMS Index Template", idx["slug"]):
			continue
		nodes = client.all(f"/index_templates/{idx['id']}/nodes/")
		flat = {}

		def collect(n):
			flat[n["id"]] = n
			for c in n.get("children") or []:
				collect(c)

		for n in nodes:
			collect(n)
		rows = []

		def walk(parent_id, level):
			for n in sorted((x for x in flat.values() if x.get("parent_id") == parent_id), key=lambda x: x["id"]):
				rows.append(
					{
						"level": level,
						"expression": translate_template(n["expression"]),
						"link_documents": 1 if n.get("link_documents") else 0,
						"enabled": 1 if n.get("enabled", True) else 0,
					}
				)
				walk(n["id"], level + 1)

		walk(idx.get("index_template_root_node_id"), 1)
		types = [t["label"] for t in client.all(f"/index_templates/{idx['id']}/document_types/")]
		frappe.get_doc(
			{
				"doctype": "DMS Index Template",
				"label": idx["label"],
				"slug": idx["slug"],
				"enabled": 1 if idx.get("enabled") else 0,
				"nodes": rows,
				"document_types": [{"document_type": t} for t in types if frappe.db.exists("DMS Document Type", t)],
			}
		).insert(ignore_permissions=True)
		log(f"Index template {idx['label']}")

	for wf in client.all("/workflow_templates/"):
		if frappe.db.exists("DMS Workflow Template", wf["internal_name"]):
			continue
		states = client.all(f"/workflow_templates/{wf['id']}/states/")
		transitions = client.all(f"/workflow_templates/{wf['id']}/transitions/")
		types = [t["label"] for t in client.all(f"/workflow_templates/{wf['id']}/document_types/")]
		frappe.get_doc(
			{
				"doctype": "DMS Workflow Template",
				"label": wf["label"],
				"internal_name": wf["internal_name"],
				"auto_launch": 1 if wf.get("auto_launch") else 0,
				"document_types": [{"document_type": t} for t in types],
				"states": [
					{"state_name": s["label"], "initial": 1 if s.get("initial") else 0, "completion": s.get("completion") or 0}
					for s in states
				],
				"transitions": [
					{
						"transition_label": t["label"],
						"origin_state": t["origin_state"]["label"],
						"destination_state": t["destination_state"]["label"],
					}
					for t in transitions
				],
			}
		).insert(ignore_permissions=True)
		log(f"Workflow {wf['label']}")
	frappe.db.commit()


# ---------------------------------------------------------------- documents
def import_documents(client, log, limit=0, skip_existing=True):
	from edms.utils.files import add_file, create_document

	docs = client.all("/documents/", limit=limit) if limit else client.all("/documents/")
	docs.sort(key=lambda d: d["id"])
	log(f"{len(docs)} documents to process")
	done = 0
	for d in docs:
		ext_id = str(d["id"])
		if skip_existing and frappe.db.exists("DMS Document", {"external_id": ext_id}):
			continue
		try:
			doc_type = d["document_type"]["label"]
			if not frappe.db.exists("DMS Document Type", doc_type):
				frappe.get_doc({"doctype": "DMS Document Type", "label": doc_type}).insert(ignore_permissions=True)
			files = sorted(client.all(f"/documents/{d['id']}/files/"), key=lambda f: f["timestamp"])
			metadata = {
				m["metadata_type"]["name"]: m.get("value") or ""
				for m in client.all(f"/documents/{d['id']}/metadata/")
				if frappe.db.exists("DMS Metadata Type", m["metadata_type"]["name"])
			}
			cabinets = [c["full_path"] for c in client.all(f"/documents/{d['id']}/cabinets/") if frappe.db.exists("DMS Cabinet", c["full_path"])]
			tags = []
			for t in client.all(f"/documents/{d['id']}/tags/"):
				if not frappe.db.exists("DMS Tag", t["label"]):
					frappe.get_doc({"doctype": "DMS Tag", "tag_name": t["label"], "color": t.get("color") or "#2490ef"}).insert(ignore_permissions=True)
				tags.append(t["label"])

			frappe.flags.edms_skip_metadata_validation = True
			doc = create_document(
				files[0]["filename"] if files else d["label"],
				None,
				document_type=doc_type,
				label=d["label"],
				description=d.get("description"),
				language=d.get("language"),
				metadata=metadata,
				cabinets=cabinets,
				tags=tags,
				external_id=ext_id,
				ignore_permissions=True,
				creation=get_datetime(d["datetime_created"].replace("T", " ").rstrip("Z")[:26]),
			)
			if d.get("uuid") and not frappe.db.exists("DMS Document", {"uuid": d["uuid"]}):
				doc.db_set("uuid", d["uuid"], update_modified=False)
			for f in files:
				content = client.download(f"/documents/{d['id']}/files/{f['id']}/download/")
				add_file(doc, f["filename"], content, action=(f.get("action") or "replace").title()
					if isinstance(f.get("action"), str) else "Replace", comment=f.get("comment"), external_id=str(f["id"]))
			for c in client.all(f"/documents/{d['id']}/comments/"):
				user = (c.get("user") or {}).get("username") or ""
				doc.add_comment("Comment", c.get("text") or "", comment_by=user)
			frappe.db.commit()
			done += 1
			log(f"[{done}] {d['label']} ({len(files)} file(s))")
		except Exception as e:
			frappe.db.rollback()
			frappe.log_error(title=f"EDMS Mayan import: document {d.get('id')}")
			log(f"Document {d.get('id')} {d.get('label')} failed: {e}")
		finally:
			frappe.flags.edms_skip_metadata_validation = False
	log(f"Imported {done} documents")
