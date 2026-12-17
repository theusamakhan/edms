"""Generate DocType JSON (and boilerplate) for the edms app.

Usage: python gen_doctypes.py <app_root>   (app_root = .../apps/edms)
Only JSON + __init__.py are always (re)written; .py/.js controllers are
written only when they do not exist yet, so hand-written logic is kept.
"""
import json
import os
import sys

APP_ROOT = sys.argv[1]
MODULE_DIR = os.path.join(APP_ROOT, "edms", "edms", "doctype")
TS = "2026-12-16 12:00:00.000000"


def scrub(s):
	return s.lower().replace(" ", "_").replace("-", "_")


def F(fieldname, fieldtype="Data", label=None, **kw):
	d = {"fieldname": fieldname, "fieldtype": fieldtype}
	if fieldtype not in ("Section Break", "Column Break", "Tab Break") or label:
		d["label"] = label if label is not None else fieldname.replace("_", " ").title()
	for k, v in kw.items():
		if isinstance(v, bool):
			v = 1 if v else 0
		d[k] = v
	return d


def SB(name, label=None, **kw):
	return F(name, "Section Break", label, **kw)


def CB(name):
	return F(name, "Column Break")


def TB(name, label):
	return F(name, "Tab Break", label)


FULL = dict(read=1, write=1, create=1, delete=1, report=1, export=1, print=1, email=1, share=1)
P_SYS = {"role": "System Manager", **FULL}
P_MGR = {"role": "DMS Manager", **FULL}
P_USER_RW = {"role": "DMS User", "read": 1, "write": 1, "create": 1, "report": 1, "export": 1, "print": 1, "email": 1, "share": 1}
P_USER_R = {"role": "DMS User", "read": 1, "report": 1, "print": 1}
P_SINGLE_SYS = {"role": "System Manager", "read": 1, "write": 1, "create": 1, "print": 1, "email": 1, "share": 1}
P_SINGLE_MGR = {"role": "DMS Manager", "read": 1, "write": 1, "create": 1, "print": 1, "email": 1, "share": 1}

DT_TYPES_LINK = "DMS Document Type Link"

DOCTYPES = []


def doctype(name, fields, perms=None, **kw):
	DOCTYPES.append((name, fields, perms, kw))


# ---------------------------------------------------------------- child tables
child = dict(istable=1, editable_grid=1)

doctype("DMS Document Type Metadata", [
	F("metadata_type", "Link", options="DMS Metadata Type", reqd=True, in_list_view=True),
	F("metadata_label", "Data", "Label", fetch_from="metadata_type.label", read_only=True, in_list_view=True),
	F("required", "Check", in_list_view=True),
], **child)

doctype("DMS Quick Label", [
	F("label", "Data", reqd=True, in_list_view=True),
	F("enabled", "Check", default="1", in_list_view=True),
], **child)

doctype("DMS Document Metadata", [
	F("metadata_type", "Link", options="DMS Metadata Type", reqd=True, in_list_view=True, columns=3),
	F("metadata_label", "Data", "Label", fetch_from="metadata_type.label", read_only=True, in_list_view=True, columns=2),
	F("value", "Data", in_list_view=True, columns=4),
	F("required", "Check", read_only=True, in_list_view=True, columns=1),
	F("lookup_options", "Small Text", read_only=True, hidden=True),
], **child)

doctype("DMS Document Cabinet", [
	F("cabinet", "Link", options="DMS Cabinet", reqd=True, in_list_view=True),
], **child)

doctype("DMS Document Tag", [
	F("tag", "Link", options="DMS Tag", reqd=True, in_list_view=True),
], **child)

doctype(DT_TYPES_LINK, [
	F("document_type", "Link", options="DMS Document Type", reqd=True, in_list_view=True),
], **child)

doctype("DMS Version Page", [
	F("document_file", "Link", options="DMS Document File", reqd=True, in_list_view=True),
	F("page_number", "Int", reqd=True, in_list_view=True),
], **child)

doctype("DMS Index Template Node", [
	F("level", "Int", default="1", reqd=True, in_list_view=True, columns=1,
	  description="1 = top level. A row's parent is the closest row above it with a lower level."),
	F("expression", "Code", options="Jinja", reqd=True, in_list_view=True, columns=6,
	  description="Jinja template. One value per line creates several nodes. Context: <code>document</code>."),
	F("link_documents", "Check", in_list_view=True, columns=2, description="Show documents at this level"),
	F("enabled", "Check", default="1", in_list_view=True, columns=1),
], **child)

doctype("DMS Index Node Document", [
	F("document", "Link", options="DMS Document", reqd=True, in_list_view=True),
	F("document_label", "Data", "Label", fetch_from="document.label", read_only=True, in_list_view=True),
], **child)

doctype("DMS Workflow State", [
	F("state_name", "Data", "State", reqd=True, in_list_view=True, columns=3),
	F("initial", "Check", in_list_view=True, columns=1),
	F("completion", "Int", "Completion %", in_list_view=True, columns=1),
	F("color", "Select", options="Gray\nBlue\nGreen\nOrange\nRed\nPurple\nYellow\nCyan\nPink", default="Gray", in_list_view=True, columns=1),
	F("description", "Small Text", in_list_view=True, columns=4),
], **child)

doctype("DMS Workflow Transition", [
	F("transition_label", "Data", "Transition", reqd=True, in_list_view=True, columns=2),
	F("origin_state", "Data", reqd=True, in_list_view=True, columns=2),
	F("destination_state", "Data", reqd=True, in_list_view=True, columns=2),
	F("allowed_role", "Link", options="Role", in_list_view=True, columns=2, description="Empty = anyone who can edit the document"),
	F("condition", "Code", options="Jinja", in_list_view=True, columns=2,
	  description="Optional Jinja expression; transition is available only when it renders a truthy value. e.g. <code>{{ document.metadata.department == 'HR' }}</code>"),
], **child)

doctype("DMS Workflow Transition Field", [
	F("transition", "Data", reqd=True, in_list_view=True, columns=2, description="Transition label"),
	F("field_name", "Data", reqd=True, in_list_view=True, columns=2),
	F("label", "Data", reqd=True, in_list_view=True, columns=2),
	F("field_type", "Select", options="Data\nSmall Text\nInt\nFloat\nDate\nDatetime\nSelect\nCheck", default="Data", in_list_view=True, columns=2),
	F("required", "Check", in_list_view=True, columns=1),
	F("options", "Small Text", description="For Select: one option per line"),
	F("help_text", "Data", in_list_view=True, columns=1),
], **child)

doctype("DMS Workflow State Action", [
	F("action_label", "Data", "Label", in_list_view=True, columns=2),
	F("state", "Data", reqd=True, in_list_view=True, columns=2),
	F("when", "Select", options="On Entry\nOn Exit", default="On Entry", in_list_view=True, columns=1),
	F("action_type", "Select", reqd=True, in_list_view=True, columns=2, options="\n".join([
		"Add Tag", "Remove Tag", "Add to Cabinet", "Remove from Cabinet", "Set Metadata", "Set Label",
		"Set Description", "Send Email", "HTTP Request", "Launch Workflow", "Trash Document"])),
	F("target", "Data", in_list_view=True, columns=2,
	  description="Tag / cabinet / metadata type / workflow internal name / comma separated e-mail recipients (Jinja) / URL (Jinja)"),
	F("value", "Code", options="Jinja", description="Jinja. Metadata value, label, description, e-mail body or HTTP JSON body"),
	F("subject", "Data", description="E-mail subject (Jinja)"),
	F("condition", "Code", options="Jinja", description="Optional; the action runs only when this renders truthy"),
	F("enabled", "Check", default="1", in_list_view=True, columns=1),
], **child)

doctype("DMS Workflow Escalation", [
	F("state", "Data", reqd=True, in_list_view=True, columns=2),
	F("transition", "Data", reqd=True, in_list_view=True, columns=2, description="Transition label to execute"),
	F("amount", "Int", reqd=True, in_list_view=True, columns=1),
	F("unit", "Select", options="minutes\nhours\ndays\nweeks", default="days", in_list_view=True, columns=1),
	F("condition", "Code", options="Jinja", columns=2),
	F("comment", "Data", in_list_view=True, columns=2),
	F("enabled", "Check", default="1", in_list_view=True, columns=1),
], **child)

doctype("DMS Workflow Log", [
	F("timestamp", "Datetime", in_list_view=True, read_only=True, columns=2),
	F("user", "Link", options="User", in_list_view=True, read_only=True, columns=2),
	F("transition", "Data", in_list_view=True, read_only=True, columns=2),
	F("origin_state", "Data", read_only=True, in_list_view=True, columns=1),
	F("destination_state", "Data", read_only=True, in_list_view=True, columns=1),
	F("comment", "Small Text", read_only=True, in_list_view=True, columns=2),
	F("extra_data", "Code", options="JSON", read_only=True),
], **child)

doctype("DMS Smart Link Condition", [
	F("inclusion", "Select", options="and\nor", default="and", in_list_view=True, columns=1),
	F("foreign_field", "Data", "Foreign Document Field", reqd=True, in_list_view=True, columns=2,
	  description="label, description, document_type, language, uuid, creation, tag, cabinet, metadata.&lt;metadata_type&gt;"),
	F("operator", "Select", reqd=True, in_list_view=True, columns=2, default="equals", options="\n".join([
		"equals", "iequals", "contains", "icontains", "startswith", "endswith", "in",
		"gt", "gte", "lt", "lte", "regex", "isnull"])),
	F("expression", "Code", options="Jinja", reqd=True, in_list_view=True, columns=3,
	  description="Rendered against the current document, e.g. <code>{{ document.metadata.reference_number }}</code>"),
	F("negated", "Check", in_list_view=True, columns=1),
	F("enabled", "Check", default="1", in_list_view=True, columns=1),
], **child)

# ---------------------------------------------------------------- settings
doctype("DMS Settings", [
	SB("sb_brand", "Branding (Documents app)"),
	F("brand_name", "Data", default="Document Management", description="Shown in the top bar of /app/dms"),
	F("footer_text", "Data", description="Shown at the bottom of the sidebar"),
	CB("cb_b"),
	F("brand_logo", "Attach Image", description="Square or wide logo, shown in the top bar"),
	SB("sb_general", "General"),
	F("default_document_type", "Link", options="DMS Document Type"),
	F("recent_documents_count", "Int", default="10", description="Rows shown in the dashboard lists"),
	CB("cb_g"),
	F("default_checkout_hours", "Int", default="24"),
	F("uncompress_archives", "Select", options="Never\nAlways\nAsk", default="Ask",
	  description="What to do with uploaded .zip files: keep, or create one document per contained file"),
	SB("sb_content", "Content extraction / OCR"),
	F("enable_text_extraction", "Check", default="1", description="Extract text layer from PDF, Office, text and e-mail files"),
	F("enable_tesseract_ocr", "Check", default="0",
	  description="OCR scanned images/PDFs with Tesseract. Requires <code>tesseract-ocr</code> and <code>poppler-utils</code> on the server and the <code>pytesseract</code> python package."),
	CB("cb_c"),
	F("ocr_language", "Data", default="eng", description="Tesseract language code(s), e.g. eng or eng+urd"),
	F("max_content_length", "Int", default="1000000", description="Maximum characters of extracted text stored per file"),
], [P_SINGLE_SYS, P_SINGLE_MGR, {"role": "DMS User", "read": 1}], issingle=1)

# ---------------------------------------------------------------- setup doctypes
doctype("DMS Metadata Type", [
	F("label", "Data", reqd=True, in_list_view=True),
	F("metadata_name", "Data", "Internal Name", reqd=True, unique=True, in_list_view=True, set_only_once=True,
	  description="Lower case, letters, numbers and underscores only. Used in templates: <code>document.metadata.&lt;internal_name&gt;</code>"),
	CB("cb1"),
	F("default_value", "Data", "Default", description="Jinja allowed, e.g. <code>{{ frappe.utils.today() }}</code>"),
	F("help_text", "Small Text"),
	SB("sb_lookup", "Lookup"),
	F("lookup", "Small Text", description="Optional list of allowed values, one per line (or comma separated). Jinja allowed."),
	SB("sb_val", "Validation & Parsing"),
	F("validation", "Select", options="\nDate\nInteger\nDecimal\nEmail\nRegular Expression", in_list_view=True),
	F("validation_arguments", "Data", depends_on="eval:doc.validation=='Regular Expression'", description="Regular expression the value must fully match"),
	CB("cb2"),
	F("parser", "Select", options="\nDate (ISO)\nUpper Case\nLower Case\nTitle Case\nStrip Whitespace\nRegular Expression Replace"),
	F("parser_arguments", "Data", depends_on="eval:doc.parser=='Regular Expression Replace'", description="<code>pattern|||replacement</code>"),
], [P_SYS, P_MGR, P_USER_R], autoname="field:metadata_name", title_field="label", show_title_field_in_link=1,
   search_fields="label", sort_field="label", sort_order="ASC", track_changes=1)

doctype("DMS Document Type", [
	F("label", "Data", reqd=True, unique=True, in_list_view=True),
	F("enabled", "Check", default="1", in_list_view=True),
	CB("cb1"),
	F("auto_ocr", "Check", "Automatic text extraction / OCR", default="1"),
	F("filename_generator", "Select", "Stored Filename", options="UUID\nOriginal\nUUID + Original", default="Original"),
	SB("sb_meta", "Metadata"),
	F("metadata", "Table", "Metadata Types", options="DMS Document Type Metadata"),
	SB("sb_ql", "Quick Labels", collapsible=1, description="Predefined labels offered when uploading"),
	F("quick_labels", "Table", options="DMS Quick Label"),
	SB("sb_ret", "Retention", collapsible=1),
	F("trash_time_period", "Int", description="Move documents to trash this long after creation (empty = never)"),
	F("trash_time_unit", "Select", options="\nhours\ndays\nweeks\nmonths\nyears"),
	CB("cb2"),
	F("delete_time_period", "Int", default="30", description="Permanently delete trashed documents after (empty = never)"),
	F("delete_time_unit", "Select", options="\nhours\ndays\nweeks\nmonths\nyears", default="days"),
	CB("cb3"),
	F("stub_pruning_enabled", "Check", "Prune document stubs", default="1", description="Delete documents that never got a file"),
	F("stub_expiration_interval", "Int", "Stub expiration (seconds)", default="86400"),
], [P_SYS, P_MGR, P_USER_R], autoname="field:label", sort_field="label", sort_order="ASC", track_changes=1)

doctype("DMS Cabinet", [
	F("cabinet_name", "Data", "Label", reqd=True, in_list_view=True, set_only_once=True),
	F("parent_dms_cabinet", "Link", "Parent Cabinet", options="DMS Cabinet", set_only_once=True, in_list_view=True),
	F("is_group", "Check", "Can have sub-cabinets", default="1"),
	CB("cb1"),
	F("full_path", "Data", read_only=True, in_list_view=True),
	F("document_count", "Int", read_only=True),
	F("description", "Small Text"),
	SB("sb_docs", "Documents"),
	F("documents_html", "HTML"),
	F("lft", "Int", hidden=True, read_only=True, no_copy=True, search_index=True),
	F("rgt", "Int", hidden=True, read_only=True, no_copy=True, search_index=True),
	F("old_parent", "Link", options="DMS Cabinet", hidden=True, read_only=True),
], [P_SYS, P_MGR, {"role": "DMS User", "read": 1, "create": 1, "write": 1, "report": 1}],
   is_tree=1, nsm_parent_field="parent_dms_cabinet", track_changes=1, sort_field="lft", sort_order="ASC")

doctype("DMS Tag", [
	F("tag_name", "Data", "Label", reqd=True, unique=True, in_list_view=True),
	F("color", "Color", default="#2490ef", in_list_view=True),
	CB("cb1"),
	F("description", "Small Text"),
	F("document_count", "Int", read_only=True, in_list_view=True),
], [P_SYS, P_MGR, {"role": "DMS User", "read": 1, "create": 1, "write": 1, "report": 1}],
   autoname="field:tag_name", sort_field="tag_name", sort_order="ASC")

# ---------------------------------------------------------------- documents
doctype("DMS Document", [
	TB("tab_document", "Document"),
	F("label", "Data", reqd=True, in_list_view=True, in_global_search=True, bold=True),
	F("document_type", "Link", options="DMS Document Type", reqd=True, in_list_view=True, in_standard_filter=True),
	F("language", "Data", default="eng"),
	CB("cb1"),
	F("status", "Select", options="Active\nTrashed", default="Active", read_only=True, in_list_view=True, in_standard_filter=True, no_copy=True),
	F("uuid", "Data", "UUID", read_only=True, no_copy=True, unique=True),
	F("file_name", "Data", "Latest File", read_only=True, no_copy=True, in_global_search=True),
	F("description", "Small Text", in_global_search=True),
	SB("sb_meta", "Metadata"),
	F("metadata", "Table", options="DMS Document Metadata"),
	SB("sb_org", "Organization"),
	F("cabinets", "Table MultiSelect", options="DMS Document Cabinet"),
	CB("cb2"),
	F("tags", "Table MultiSelect", options="DMS Document Tag"),
	SB("sb_file", "Latest File", collapsible=1),
	F("latest_file", "Link", options="DMS Document File", read_only=True, no_copy=True),
	F("file_url", "Data", read_only=True, no_copy=True, hidden=True),
	F("mimetype", "Data", "MIME Type", read_only=True, no_copy=True, in_standard_filter=True),
	CB("cb3"),
	F("file_size", "Int", "Size (bytes)", read_only=True, no_copy=True),
	F("page_count", "Int", read_only=True, no_copy=True),
	F("checksum", "Data", "Checksum (SHA-256)", read_only=True, no_copy=True, search_index=True),
	SB("sb_checkout", "Check-out", collapsible=1, depends_on="checked_out"),
	F("checked_out", "Check", read_only=True, no_copy=True, in_standard_filter=True),
	F("checked_out_by", "Link", options="User", read_only=True, no_copy=True),
	CB("cb4"),
	F("checkout_expiration", "Datetime", read_only=True, no_copy=True),
	F("block_new_file", "Check", read_only=True, no_copy=True),
	SB("sb_trash", "Trash", depends_on="eval:doc.status=='Trashed'"),
	F("trashed_on", "Datetime", read_only=True, no_copy=True),
	CB("cb5"),
	F("trashed_by", "Link", options="User", read_only=True, no_copy=True),
	TB("tab_preview", "Preview"),
	F("preview_html", "HTML"),
	TB("tab_files", "Files & Versions"),
	F("files_html", "HTML"),
	TB("tab_workflows", "Workflows"),
	F("workflows_html", "HTML"),
	TB("tab_links", "Related"),
	F("related_html", "HTML"),
	TB("tab_content", "Content"),
	F("ocr_status", "Select", "Text Extraction Status", options="\nPending\nProcessing\nDone\nNo Text\nFailed", read_only=True, no_copy=True),
	F("content", "Long Text", no_copy=True, in_global_search=True, description="Extracted / OCR text of the latest file. Editable."),
	TB("tab_signatures", "Signatures"),
	F("signatures_html", "HTML"),
	F("external_id", "Data", hidden=True, read_only=True, no_copy=True, search_index=True),
	F("is_stub", "Check", hidden=True, read_only=True, no_copy=True, default="1"),
], [P_SYS, P_MGR, P_USER_RW], autoname="DOC-.#####", title_field="label", show_title_field_in_link=1,
   search_fields="label,document_type,file_name", track_changes=1, track_views=1, image_field=None,
   sort_field="creation", sort_order="DESC", allow_import=1)

doctype("DMS Document File", [
	F("document", "Link", options="DMS Document", reqd=True, in_list_view=True, in_standard_filter=True),
	F("filename", "Data", in_list_view=True, in_global_search=True),
	F("file", "Attach", read_only=True),
	F("action", "Select", options="Replace\nAppend\nKeep", default="Replace",
	  description="Replace: new version with these pages. Append: new version adds these pages. Keep: no new version."),
	F("comment", "Small Text"),
	CB("cb1"),
	F("mimetype", "Data", "MIME Type", read_only=True, in_list_view=True),
	F("size", "Int", "Size (bytes)", read_only=True, in_list_view=True),
	F("page_count", "Int", read_only=True),
	F("checksum", "Data", "Checksum (SHA-256)", read_only=True, search_index=True),
	F("is_latest", "Check", read_only=True, in_list_view=True),
	F("file_doc", "Link", "File Record", options="File", read_only=True, hidden=True),
	SB("sb_content", "Content", collapsible=1),
	F("content", "Long Text", read_only=True),
	F("external_id", "Data", hidden=True, read_only=True, search_index=True),
], [P_SYS, P_MGR, {"role": "DMS User", "read": 1, "create": 1, "write": 1, "report": 1, "print": 1}],
   autoname="DOCF-.######", title_field="filename", sort_field="creation", sort_order="DESC")

doctype("DMS Document Version", [
	F("document", "Link", options="DMS Document", reqd=True, in_list_view=True, in_standard_filter=True),
	F("version_number", "Int", read_only=True, in_list_view=True),
	F("active", "Check", in_list_view=True),
	CB("cb1"),
	F("comment", "Small Text"),
	F("page_count", "Int", read_only=True, in_list_view=True),
	SB("sb_pages", "Pages"),
	F("pages", "Table", options="DMS Version Page"),
], [P_SYS, P_MGR, {"role": "DMS User", "read": 1, "create": 1, "write": 1, "report": 1}],
   autoname="DOCV-.######", sort_field="creation", sort_order="DESC")

doctype("DMS Favorite", [
	F("user", "Link", options="User", reqd=True, default="__user", in_list_view=True, in_standard_filter=True),
	F("document", "Link", options="DMS Document", reqd=True, in_list_view=True),
	F("document_label", "Data", "Label", fetch_from="document.label", read_only=True, in_list_view=True),
], [P_SYS, P_MGR, {"role": "DMS User", "read": 1, "create": 1, "delete": 1, "if_owner": 1}],
   autoname="hash", sort_field="creation", sort_order="DESC")

doctype("DMS Checkout", [
	F("document", "Link", options="DMS Document", reqd=True, in_list_view=True, in_standard_filter=True),
	F("user", "Link", options="User", reqd=True, in_list_view=True, in_standard_filter=True),
	F("status", "Select", options="Active\nChecked In\nExpired", default="Active", read_only=True, in_list_view=True, in_standard_filter=True),
	CB("cb1"),
	F("checkout_on", "Datetime", read_only=True, in_list_view=True),
	F("expiration", "Datetime", reqd=True),
	F("block_new_file", "Check", default="1", description="Only the user who checked out may upload new files"),
	SB("sb_in", "Check-in"),
	F("checked_in_on", "Datetime", read_only=True),
	CB("cb2"),
	F("checked_in_by", "Link", options="User", read_only=True),
	F("forced", "Check", "Forced check-in", read_only=True),
], [P_SYS, P_MGR, {"role": "DMS User", "read": 1, "create": 1, "write": 1, "report": 1}],
   autoname="CHK-.#####", sort_field="creation", sort_order="DESC")

doctype("DMS Signature Capture", [
	F("document", "Link", options="DMS Document", reqd=True, in_list_view=True, in_standard_filter=True),
	F("internal_name", "Data", in_list_view=True),
	F("text", "Small Text", description="Text shown with the signature, e.g. name and designation"),
	CB("cb1"),
	F("signed_by", "Link", options="User", default="__user", read_only=True, in_list_view=True),
	F("signed_on", "Datetime", default="Now", read_only=True, in_list_view=True),
	SB("sb_sig", "Signature"),
	F("signature", "Signature", reqd=True),
], [P_SYS, P_MGR, {"role": "DMS User", "read": 1, "create": 1, "report": 1}],
   autoname="SIG-.#####", sort_field="creation", sort_order="DESC")

# ---------------------------------------------------------------- indexes
doctype("DMS Index Template", [
	F("label", "Data", reqd=True, in_list_view=True),
	F("slug", "Data", reqd=True, unique=True, in_list_view=True, set_only_once=True),
	F("enabled", "Check", default="1", in_list_view=True),
	CB("cb1"),
	F("document_types", "Table MultiSelect", options=DT_TYPES_LINK, description="Empty = all document types"),
	SB("sb_nodes", "Index Tree"),
	F("nodes", "Table", options="DMS Index Template Node"),
	F("help_html", "HTML", options="""<div class="text-muted small">
<b>Examples</b> (Jinja):<br>
<code>{{ document.creation.strftime('%Y') }}</code> &rarr; year created<br>
<code>{{ document.creation|dms_date('%m - %B') }}</code> &rarr; month<br>
<code>{{ document.document_type }}</code>, <code>{{ document.metadata.department }}</code>,
<code>{{ document.tags|join('\\n') }}</code> (one node per tag), <code>{{ document.label[0]|upper }}</code></div>"""),
], [P_SYS, P_MGR, P_USER_R], autoname="field:slug", title_field="label", track_changes=1)

doctype("DMS Index Node", [
	F("node_value", "Data", "Value", reqd=True, in_list_view=True),
	F("index_template", "Link", options="DMS Index Template", in_list_view=True, in_standard_filter=True, read_only=True),
	F("parent_dms_index_node", "Link", "Parent", options="DMS Index Node", read_only=True),
	F("is_group", "Check", default="1", read_only=True),
	CB("cb1"),
	F("full_path", "Small Text", read_only=True),
	F("template_level", "Int", read_only=True),
	F("document_count", "Int", read_only=True, in_list_view=True),
	SB("sb_docs", "Documents"),
	F("documents", "Table", options="DMS Index Node Document", read_only=True),
	F("lft", "Int", hidden=True, read_only=True, no_copy=True, search_index=True),
	F("rgt", "Int", hidden=True, read_only=True, no_copy=True, search_index=True),
	F("old_parent", "Link", options="DMS Index Node", hidden=True, read_only=True),
], [P_SYS, P_MGR, P_USER_R], is_tree=1, nsm_parent_field="parent_dms_index_node", autoname="hash",
   title_field="node_value", show_title_field_in_link=1, sort_field="lft", sort_order="ASC")

# ---------------------------------------------------------------- workflows
doctype("DMS Workflow Template", [
	TB("tab_main", "Workflow"),
	F("label", "Data", reqd=True, in_list_view=True),
	F("internal_name", "Data", reqd=True, unique=True, set_only_once=True, in_list_view=True),
	CB("cb1"),
	F("auto_launch", "Check", default="1", description="Launch automatically for new documents of the selected types"),
	F("enabled", "Check", default="1", in_list_view=True),
	SB("sb_types", ""),
	F("document_types", "Table MultiSelect", options=DT_TYPES_LINK),
	SB("sb_states", "States"),
	F("states", "Table", options="DMS Workflow State"),
	SB("sb_diagram", "Diagram"),
	F("diagram_html", "HTML"),
	TB("tab_transitions", "Transitions"),
	F("transitions", "Table", options="DMS Workflow Transition"),
	SB("sb_tf", "Transition Fields", description="Extra data asked for when a transition is executed"),
	F("transition_fields", "Table", options="DMS Workflow Transition Field"),
	TB("tab_actions", "State Actions"),
	F("state_actions", "Table", options="DMS Workflow State Action"),
	TB("tab_escalations", "Escalations"),
	F("escalations", "Table", options="DMS Workflow Escalation"),
], [P_SYS, P_MGR, P_USER_R], autoname="field:internal_name", title_field="label", show_title_field_in_link=1, track_changes=1)

doctype("DMS Workflow Instance", [
	F("document", "Link", options="DMS Document", reqd=True, in_list_view=True, in_standard_filter=True, read_only=True),
	F("workflow_template", "Link", options="DMS Workflow Template", reqd=True, in_list_view=True, in_standard_filter=True, read_only=True),
	F("document_label", "Data", "Document Label", fetch_from="document.label", read_only=True),
	CB("cb1"),
	F("current_state", "Data", read_only=True, in_list_view=True, in_standard_filter=True),
	F("completion", "Int", "Completion %", read_only=True, in_list_view=True),
	F("state_entered_on", "Datetime", read_only=True),
	SB("sb_ctx", "Context", collapsible=1),
	F("context", "Code", options="JSON", read_only=True, description="Data collected by transition fields"),
	SB("sb_log", "Log"),
	F("log", "Table", options="DMS Workflow Log", read_only=True),
], [P_SYS, P_MGR, {"role": "DMS User", "read": 1, "report": 1}],
   autoname="WFI-.######", sort_field="modified", sort_order="DESC")

# ---------------------------------------------------------------- links
doctype("DMS Smart Link", [
	F("label", "Data", reqd=True, unique=True, in_list_view=True),
	F("dynamic_label", "Data", description="Optional Jinja, e.g. <code>Same reference: {{ document.metadata.reference_number }}</code>"),
	CB("cb1"),
	F("enabled", "Check", default="1", in_list_view=True),
	F("document_types", "Table MultiSelect", options=DT_TYPES_LINK, description="Document types for which this link is shown"),
	SB("sb_cond", "Conditions", description="Documents (any type) matching these conditions are shown as related."),
	F("conditions", "Table", options="DMS Smart Link Condition"),
], [P_SYS, P_MGR, P_USER_R], autoname="field:label")

doctype("DMS Web Link", [
	F("label", "Data", reqd=True, unique=True, in_list_view=True),
	F("enabled", "Check", default="1", in_list_view=True),
	CB("cb1"),
	F("document_types", "Table MultiSelect", options=DT_TYPES_LINK),
	SB("sb_t", ""),
	F("template", "Small Text", "URL Template", reqd=True,
	  description="Jinja, e.g. <code>https://www.google.com/search?q={{ document.label|urlencode }}</code>"),
], [P_SYS, P_MGR, P_USER_R], autoname="field:label")

# ---------------------------------------------------------------- misc
doctype("DMS Sequence", [
	F("label", "Data", reqd=True, in_list_view=True),
	F("internal_name", "Data", reqd=True, unique=True, set_only_once=True, in_list_view=True,
	  description="Use in templates: <code>{{ dms_sequence_next('internal_name') }}</code>"),
	CB("cb1"),
	F("value", "Int", default="0", in_list_view=True),
	F("increment", "Int", default="1"),
], [P_SYS, P_MGR, P_USER_R], autoname="field:internal_name")

doctype("DMS Announcement", [
	F("label", "Data", reqd=True, in_list_view=True),
	F("enabled", "Check", default="1", in_list_view=True),
	CB("cb1"),
	F("start_datetime", "Datetime", in_list_view=True),
	F("end_datetime", "Datetime", in_list_view=True),
	SB("sb_t", ""),
	F("text", "Text Editor", reqd=True),
], [P_SYS, P_MGR, P_USER_R], autoname="ANN-.#####", title_field="label", sort_field="creation", sort_order="DESC")

doctype("DMS Source", [
	F("label", "Data", reqd=True, unique=True, in_list_view=True),
	F("source_type", "Select", options="Web Form\nWatch Folder\nEmail", default="Web Form", reqd=True, in_list_view=True),
	F("enabled", "Check", default="1", in_list_view=True),
	CB("cb1"),
	F("document_type", "Link", options="DMS Document Type", description="Document type for documents created by this source"),
	F("uncompress", "Select", options="Never\nAlways", default="Never", description="Create one document per file inside .zip archives"),
	F("cabinet", "Link", "Add to Cabinet", options="DMS Cabinet"),
	F("tag", "Link", "Attach Tag", options="DMS Tag"),
	SB("sb_folder", "Watch Folder", depends_on="eval:doc.source_type=='Watch Folder'"),
	F("folder_path", "Data", description="Absolute path on the server, readable by the bench user. Polled every 5 minutes."),
	F("file_pattern", "Data", default="*", description="Glob pattern, e.g. *.pdf"),
	CB("cb2"),
	F("include_subdirectories", "Check"),
	F("delete_after_upload", "Check", default="1", description="If off, processed files are moved to a <code>processed</code> sub folder"),
	SB("sb_email", "Email", depends_on="eval:doc.source_type=='Email'"),
	F("email_account", "Link", options="Email Account", description="Incoming e-mails received by this account create documents"),
	CB("cb3"),
	F("store_email_body", "Check", default="1", description="Also store the e-mail body as a document"),
	F("attachments_only", "Check", default="0"),
	SB("sb_status", "Status", collapsible=1),
	F("last_run", "Datetime", read_only=True),
	F("last_error", "Small Text", read_only=True),
], [P_SYS, P_MGR, P_USER_R], autoname="field:label")

doctype("DMS Mayan Import", [
	SB("sb_conn", "Mayan EDMS Connection"),
	F("server_url", "Data", "Server URL", description="e.g. http://192.168.0.113"),
	F("username", "Data"),
	F("password", "Password"),
	CB("cb1"),
	F("import_setup", "Check", "Import setup (document & metadata types, cabinets, tags, index templates)", default="1"),
	F("import_documents", "Check", "Import documents (all files, metadata, cabinets, tags, comments)", default="1"),
	F("document_limit", "Int", description="0 = all documents. Use a small number for a trial run."),
	F("skip_existing", "Check", default="1", description="Skip documents already imported (matched on Mayan document id)"),
	SB("sb_status", "Status"),
	F("status", "Data", read_only=True),
	F("last_run", "Datetime", read_only=True),
	F("import_log", "Long Text", "Log", read_only=True),
], [P_SINGLE_SYS, P_SINGLE_MGR], issingle=1)


# ---------------------------------------------------------------- writer
def build(name, fields, perms, kw):
	d = {
		"actions": [],
		"creation": TS,
		"doctype": "DocType",
		"engine": "InnoDB",
		"field_order": [f["fieldname"] for f in fields],
		"fields": fields,
		"index_web_pages_for_search": 0,
		"links": [],
		"modified": TS,
		"modified_by": "Administrator",
		"module": "EDMS",
		"name": name,
		"owner": "Administrator",
		"permissions": [] if kw.get("istable") else (perms or [P_SYS, P_MGR]),
		"sort_field": "modified",
		"sort_order": "DESC",
		"states": [],
	}
	for k, v in kw.items():
		if v is None:
			continue
		d[k] = v
	if kw.get("istable"):
		d.pop("sort_field", None)
		d.pop("sort_order", None)
		d["track_changes"] = 0
	if kw.get("autoname") == "hash":
		d["naming_rule"] = "Random"
	elif str(kw.get("autoname", "")).startswith("field:"):
		d["naming_rule"] = "By fieldname"
	elif kw.get("autoname"):
		d["naming_rule"] = "Expression (old style)"
	return d


def write(path, content, overwrite=True):
	if not overwrite and os.path.exists(path):
		return
	with open(path, "w", encoding="utf-8", newline="\n") as f:
		f.write(content)


for name, fields, perms, kw in DOCTYPES:
	folder = os.path.join(MODULE_DIR, scrub(name))
	os.makedirs(folder, exist_ok=True)
	write(os.path.join(folder, "__init__.py"), "")
	write(os.path.join(folder, scrub(name) + ".json"), json.dumps(build(name, fields, perms, kw), indent=1, sort_keys=True) + "\n")
	cls = name.replace(" ", "")
	base = "NestedSet" if kw.get("is_tree") else "Document"
	imp = "from frappe.utils.nestedset import NestedSet" if base == "NestedSet" else "from frappe.model.document import Document"
	extra = f'\n\tnsm_parent_field = "{kw["nsm_parent_field"]}"\n' if base == "NestedSet" else "\n\tpass\n"
	write(os.path.join(folder, scrub(name) + ".py"),
		f"# Copyright (c) 2026, DeliveryDevs and contributors\n# For license information, please see license.txt\n\n{imp}\n\n\nclass {cls}({base}):{extra}",
		overwrite=False)

print("generated", len(DOCTYPES), "doctypes")
