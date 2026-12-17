"""Metadata type lookup, parsing and validation (equivalent of Mayan metadata parsers / validators)."""

import re

import frappe
from frappe import _
from frappe.utils import flt, getdate

from edms.utils.templating import render


def get_metadata_type(name):
	return frappe.get_cached_doc("DMS Metadata Type", name)


def get_lookup_options(mt, doc=None):
	if isinstance(mt, str):
		mt = get_metadata_type(mt)
	if not mt.lookup:
		return []
	raw = mt.lookup
	if "{" in raw:
		raw = render(raw, doc)
	sep = "\n" if "\n" in raw.strip() else ","
	return [x.strip() for x in raw.split(sep) if x.strip()]


def get_default_value(mt, doc=None):
	if isinstance(mt, str):
		mt = get_metadata_type(mt)
	if not mt.default_value:
		return ""
	if "{" in mt.default_value:
		return render(mt.default_value, doc).strip()
	return mt.default_value


def parse_value(mt, value):
	if value is None:
		return value
	if isinstance(mt, str):
		mt = get_metadata_type(mt)
	v = str(value)
	parser = mt.parser
	if parser == "Strip Whitespace":
		v = v.strip()
	elif parser == "Upper Case":
		v = v.upper()
	elif parser == "Lower Case":
		v = v.lower()
	elif parser == "Title Case":
		v = v.title()
	elif parser == "Date (ISO)" and v.strip():
		try:
			v = str(getdate(v.strip()))
		except Exception:
			pass
	elif parser == "Regular Expression Replace" and mt.parser_arguments:
		pattern, _sep, repl = mt.parser_arguments.partition("|||")
		v = re.sub(pattern, repl, v)
	return v


def validate_value(mt, value, doc=None):
	"""Raise frappe.ValidationError when value is not valid for metadata type mt."""
	if value in (None, ""):
		return
	if isinstance(mt, str):
		mt = get_metadata_type(mt)
	value = str(value)
	label = mt.label
	validation = mt.validation

	if validation == "Date":
		try:
			getdate(value)
		except Exception:
			frappe.throw(_("{0}: <b>{1}</b> is not a valid date").format(label, value))
	elif validation == "Integer":
		if not re.fullmatch(r"[-+]?\d+", value.strip()):
			frappe.throw(_("{0}: <b>{1}</b> is not a valid integer").format(label, value))
	elif validation == "Decimal":
		try:
			float(value.replace(",", ""))
		except ValueError:
			frappe.throw(_("{0}: <b>{1}</b> is not a valid number").format(label, value))
	elif validation == "Email":
		frappe.utils.validate_email_address(value, throw=True)
	elif validation == "Regular Expression" and mt.validation_arguments:
		if not re.fullmatch(mt.validation_arguments, value):
			frappe.throw(_("{0}: <b>{1}</b> does not match the required format").format(label, value))

	options = get_lookup_options(mt, doc)
	if options and value not in options:
		frappe.throw(
			_("{0}: <b>{1}</b> is not an allowed value. Allowed: {2}").format(label, value, ", ".join(options))
		)


def get_document_type_metadata(document_type, doc=None):
	"""Metadata definition used by the upload dialog."""
	if not document_type:
		return []
	dt = frappe.get_cached_doc("DMS Document Type", document_type)
	out = []
	for row in dt.metadata:
		mt = get_metadata_type(row.metadata_type)
		out.append(
			{
				"metadata_type": mt.name,
				"label": mt.label,
				"required": row.required,
				"default": get_default_value(mt, doc),
				"options": get_lookup_options(mt, doc),
				"validation": mt.validation,
				"help": mt.help_text,
			}
		)
	return out


def to_number(value):
	return flt(str(value).replace(",", ""))
