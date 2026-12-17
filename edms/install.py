import frappe

ROLES = ("DMS Manager", "DMS User")


def refresh_module_map():
	"""Frappe v15 may still hold a module map cached before this app was installed."""
	try:
		frappe.cache.delete_value(["app_modules", "module_app"])
	except Exception:
		pass
	for attr in ("module_app", "app_modules"):
		if hasattr(frappe.local, attr):
			setattr(frappe.local, attr, None)
	try:
		frappe.setup_module_map()
	except Exception:
		pass


def after_install():
	refresh_module_map()
	ensure_roles()
	create_defaults()
	frappe.db.commit()


def after_migrate():
	ensure_roles()


def ensure_roles():
	for role in ROLES:
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(ignore_permissions=True)


def create_defaults():
	if not frappe.db.exists("DMS Document Type", "Default"):
		frappe.get_doc({"doctype": "DMS Document Type", "label": "Default", "auto_ocr": 1}).insert(
			ignore_permissions=True
		)

	settings = frappe.get_single("DMS Settings")
	if not settings.default_document_type:
		settings.default_document_type = "Default"
		settings.recent_documents_count = settings.recent_documents_count or 10
		settings.default_checkout_hours = settings.default_checkout_hours or 24
		settings.enable_text_extraction = 1
		settings.ocr_language = settings.ocr_language or "eng"
		settings.max_content_length = settings.max_content_length or 1000000
		settings.uncompress_archives = settings.uncompress_archives or "Ask"
		settings.save(ignore_permissions=True)

	if not frappe.db.exists("DMS Index Template", "creation_date"):
		frappe.get_doc(
			{
				"doctype": "DMS Index Template",
				"label": "Creation date",
				"slug": "creation_date",
				"enabled": 1,
				"nodes": [
					{"level": 1, "expression": "{{ document.creation|dms_date('%Y') }}", "link_documents": 0, "enabled": 1},
					{"level": 2, "expression": "{{ document.creation|dms_date('%m') }}", "link_documents": 1, "enabled": 1},
				],
			}
		).insert(ignore_permissions=True)

	if not frappe.db.exists("DMS Index Template", "document_type"):
		frappe.get_doc(
			{
				"doctype": "DMS Index Template",
				"label": "Document type",
				"slug": "document_type",
				"enabled": 1,
				"nodes": [{"level": 1, "expression": "{{ document.document_type }}", "link_documents": 1, "enabled": 1}],
			}
		).insert(ignore_permissions=True)

	if not frappe.db.exists("DMS Source", "Default"):
		frappe.get_doc({"doctype": "DMS Source", "label": "Default", "source_type": "Web Form", "enabled": 1}).insert(
			ignore_permissions=True
		)
