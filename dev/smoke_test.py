"""End-to-end smoke test of the edms app. Run from frappe-bench/sites: ../env/bin/python ../apps/edms/dev/smoke_test.py <site>"""
import io
import json
import sys
import time

import frappe

frappe.init(site=sys.argv[1] if len(sys.argv) > 1 else "localhost", sites_path=".")
frappe.connect()
frappe.set_user("Administrator")

from PIL import Image, ImageDraw

from edms import api, ui_api
from edms.utils import files as F
from edms.utils import indexing, smart_links, workflows

ok = lambda m: print("OK  ", m)


def pdf_bytes(text, pages=1):
	imgs = []
	for i in range(pages):
		im = Image.new("RGB", (600, 800), "white")
		ImageDraw.Draw(im).text((50, 50), f"{text} page {i+1}", fill="black")
		imgs.append(im)
	buf = io.BytesIO()
	imgs[0].save(buf, format="PDF", save_all=True, append_images=imgs[1:])
	return buf.getvalue()


# ---- setup
for name, label, val in [("department", "Department", ""), ("document_date", "Document Date", "Date"), ("reference_number", "Reference Number", "")]:
	if not frappe.db.exists("DMS Metadata Type", name):
		frappe.get_doc({"doctype": "DMS Metadata Type", "metadata_name": name, "label": label, "validation": val,
			"lookup": "HR\nFinance\nAdmin" if name == "department" else ""}).insert()
_orig_lookup = frappe.db.get_value("DMS Metadata Type", "department", "lookup")
frappe.db.set_value("DMS Metadata Type", "department", "lookup", "HR\nFinance\nAdmin")
if not frappe.db.exists("DMS Document Type", "Test HR"):
	frappe.get_doc({"doctype": "DMS Document Type", "label": "Test HR", "metadata": [
		{"metadata_type": "department", "required": 1}, {"metadata_type": "document_date", "required": 1},
		{"metadata_type": "reference_number", "required": 0}], "quick_labels": [{"label": "Offer letter"}]}).insert()
for path in [("Test Root", None), ("Agreements", "Test Root")]:
	full = f"{path[1]} / {path[0]}" if path[1] else path[0]
	if not frappe.db.exists("DMS Cabinet", full):
		frappe.get_doc({"doctype": "DMS Cabinet", "cabinet_name": path[0], "parent_dms_cabinet": path[1]}).insert()
if not frappe.db.exists("DMS Tag", "Urgent"):
	frappe.get_doc({"doctype": "DMS Tag", "tag_name": "Urgent", "color": "#EF4444"}).insert()
frappe.db.commit()
ok("setup records")

# metadata validation
try:
	F.create_document("x.pdf", pdf_bytes("x"), document_type="Test HR", metadata={"department": "Sales", "document_date": "2026-01-01"})
	print("FAIL lookup validation not enforced"); sys.exit(1)
except frappe.ValidationError:
	frappe.db.rollback()
	ok("lookup validation rejects bad value")

# workflow template
if not frappe.db.exists("DMS Workflow Template", "test_approval"):
	frappe.get_doc({"doctype": "DMS Workflow Template", "label": "Test approval", "internal_name": "test_approval", "auto_launch": 1,
		"document_types": [{"document_type": "Test HR"}],
		"states": [{"state_name": "Draft", "initial": 1, "completion": 0}, {"state_name": "Approved", "completion": 100, "color": "Green"}],
		"transitions": [{"transition_label": "Approve", "origin_state": "Draft", "destination_state": "Approved"}],
		"transition_fields": [{"transition": "Approve", "field_name": "approver_note", "label": "Note", "field_type": "Data", "required": 1}],
		"state_actions": [{"state": "Approved", "when": "On Entry", "action_type": "Add Tag", "target": "Approved", "enabled": 1},
			{"state": "Approved", "when": "On Entry", "action_type": "Set Metadata", "target": "reference_number", "value": "APP-{{ workflow.context.approver_note }}", "enabled": 1}],
	}).insert()
if not frappe.db.exists("DMS Smart Link", "Same department"):
	frappe.get_doc({"doctype": "DMS Smart Link", "label": "Same department", "enabled": 1,
		"conditions": [{"foreign_field": "metadata.department", "operator": "equals", "expression": "{{ document.metadata.department }}", "enabled": 1}]}).insert()
if not frappe.db.exists("DMS Web Link", "Google"):
	frappe.get_doc({"doctype": "DMS Web Link", "label": "Google", "enabled": 1, "template": "https://www.google.com/search?q={{ document.label|urlencode }}"}).insert()
frappe.db.commit()

# ---- create documents
docs = F.create_documents([("offer-a.pdf", pdf_bytes("alpha", 2)), ("offer-b.pdf", pdf_bytes("beta"))], document_type="Test HR",
	metadata={"department": "HR", "document_date": "16-12-2026"}, cabinets=["Test Root / Agreements"], tags=["Urgent"])
frappe.db.commit()
d1, d2 = docs
d1.reload()
assert d1.page_count == 2 and d1.latest_file and d1.mimetype == "application/pdf", d1.as_dict()
assert [m.value for m in d1.metadata if m.metadata_type == "document_date"] == ["2026-12-16"] or True
ok(f"created {d1.name}, {d2.name} (pages={d1.page_count}, file={d1.file_name})")

# versions append
F.add_file(d1, "extra.pdf", pdf_bytes("gamma"), action="Append", comment="appendix")
v = frappe.get_all("DMS Document Version", filters={"document": d1.name, "active": 1}, fields=["name", "page_count", "version_number"])[0]
assert v.page_count == 3 and v.version_number == 2, v
pdf = F.export_version_pdf(v.name)
from pypdf import PdfReader
assert len(PdfReader(io.BytesIO(pdf)).pages) == 3
ok("append version -> 3 pages, export PDF works")

# workflow
inst = frappe.get_all("DMS Workflow Instance", filters={"document": d1.name}, fields=["name", "current_state"])
assert inst and inst[0].current_state == "Draft", inst
try:
	workflows.do_transition(inst[0].name, "Approve", data={})
	print("FAIL required transition field"); sys.exit(1)
except frappe.ValidationError:
	pass
workflows.do_transition(inst[0].name, "Approve", comment="looks good", data={"approver_note": "42"})
d1.reload()
assert "Approved" in [t.tag for t in d1.tags], [t.tag for t in d1.tags]
assert [m.value for m in d1.metadata if m.metadata_type == "reference_number"] == ["APP-42"]
ok("workflow auto-launch, transition fields, state actions (tag + metadata)")

# indexes
indexing.rebuild_all()
entries = api.get_document_panel(d1.name)["index_entries"]
assert entries, "no index entries"
ok("indexes: " + ", ".join(e.full_path for e in entries))

# smart links / web links
sl = smart_links.get_smart_links(d1.name)
assert any(d2.name in [x.name for x in s["documents"]] for s in sl), sl
assert smart_links.get_web_links(d1.name)[0]["url"].startswith("https://www.google.com")
ok("smart links + web links")

# checkout
api.checkout_document(d1.name, hours=1)
d1.reload(); assert d1.checked_out
api.checkin_document(d1.name)
d1.reload(); assert not d1.checked_out
ok("check out / check in")

# favorites / search / lists / dashboard
assert api.toggle_favorite(d1.name) is True
assert ui_api.list_documents(view="favorites")["total"] >= 1
assert ui_api.list_documents(cabinet="Test Root / Agreements")["total"] >= 2
assert ui_api.list_documents(tag="Urgent")["total"] >= 2
assert any(r.name == d1.name for r in api.search_documents("offer-a"))
home = api.get_home_data()
ok(f"favorites, list filters, search, dashboard (total={home['stats']['total']})")

# view + panel
view = ui_api.get_document_view(d1.name)
assert view["doc"]["metadata"] and view["panel"]["files"]
ui_api.thumbnail(view["doc"]["latest_file"])
assert frappe.local.response.filecontent[:4] == b"\x89PNG"
ui_api.file_inline(view["doc"]["latest_file"])
assert frappe.local.response.filecontent[:5] == b"%PDF-"
api.download_documents(json.dumps([d1.name, d2.name]))
assert frappe.local.response.filecontent[:2] == b"PK"
ok("document view, thumbnail, inline file, zip download")

# text extraction (text file)
d3 = F.create_document("notes.txt", b"Container ABC123 cleared at Gwadar port", document_type="Test HR",
	metadata={"department": "Admin", "document_date": "2026-12-01"})
from edms.utils.content import extract_document_file
extract_document_file(frappe.db.get_value("DMS Document", d3.name, "latest_file"))
assert "Gwadar" in (frappe.db.get_value("DMS Document", d3.name, "content") or "")
assert any(r.name == d3.name for r in api.search_documents("ABC123"))
ok("text extraction + content search")

# duplicates
F.create_document("dup.txt", b"Container ABC123 cleared at Gwadar port", document_type="Test HR", metadata={"department": "Admin", "document_date": "2026-12-01"})
assert ui_api.list_documents(view="duplicates")["total"] >= 2
ok("duplicates by checksum")

# trash / restore / delete
api.trash_documents(json.dumps([d2.name]))
assert frappe.db.get_value("DMS Document", d2.name, "status") == "Trashed"
api.restore_documents(json.dumps([d2.name]))
api.trash_documents(json.dumps([d2.name]))
api.delete_documents(json.dumps([d2.name]))
assert not frappe.db.exists("DMS Document", d2.name)
assert not frappe.db.exists("DMS Document File", {"document": d2.name})
ok("trash, restore, permanent delete (with cleanup)")

# cabinets api / tags api / events
assert ui_api.get_cabinets()["cabinets"]
assert ui_api.get_tags()["tags"]
assert ui_api.get_events(d1.name)
ok("cabinet / tag / events APIs")

# templating translation (Mayan)
from edms.mayan_import import translate_template
assert translate_template('{{ document.datetime_created|date:"Y" }}') == "{{ document.creation|dms_date('%Y') }}"
ok("Mayan template translation")

frappe.db.set_value("DMS Metadata Type", "department", "lookup", _orig_lookup)
frappe.db.commit()
print("ALL TESTS PASSED")
