"""Smart links: dynamic relations between documents based on conditions, and web links."""

import re

import frappe
from frappe import _
from frappe.utils import cint

from edms.utils.templating import get_document_context, render

DOC_FIELDS = {
	"name",
	"label",
	"description",
	"document_type",
	"language",
	"uuid",
	"creation",
	"modified",
	"file_name",
	"mimetype",
	"checksum",
	"owner",
	"content",
}


def _applies(link, document_type):
	types = [r.document_type for r in link.document_types]
	return not types or document_type in types


def get_smart_links(document):
	doc = frappe.get_doc("DMS Document", document)
	ctx = get_document_context(doc)
	out = []
	for name in frappe.get_all("DMS Smart Link", filters={"enabled": 1}, pluck="name"):
		link = frappe.get_cached_doc("DMS Smart Link", name)
		if not _applies(link, doc.document_type):
			continue
		try:
			names = resolve(link, ctx)
			label = render(link.dynamic_label, ctx).strip() if link.dynamic_label else link.label
		except Exception as e:
			out.append({"smart_link": link.name, "label": link.label, "error": str(e), "documents": []})
			continue
		docs = []
		if names:
			docs = frappe.get_list(
				"DMS Document",
				filters={"name": ("in", list(names)), "status": "Active"},
				fields=["name", "label", "document_type", "creation"],
				order_by="creation desc",
				limit_page_length=100,
			)
		out.append({"smart_link": link.name, "label": label or link.label, "documents": docs})
	return out


def resolve(link, ctx):
	result = None
	for c in link.conditions:
		if not cint(c.enabled):
			continue
		value = render(c.expression, ctx).strip()
		names = set(match(c.foreign_field.strip(), c.operator, value))
		if cint(c.negated):
			names = set(frappe.get_all("DMS Document", filters={"status": "Active"}, pluck="name")) - names
		if result is None:
			result = names
		elif c.inclusion == "or":
			result |= names
		else:
			result &= names
	result = result or set()
	result.discard(ctx.name)
	return result


def _like(value):
	return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def match(field, operator, value):
	"""Return names of documents whose `field` matches `operator value`."""
	params = []
	if field.startswith("metadata."):
		col, table, extra = "t.value", "`tabDMS Document Metadata` t", "and t.metadata_type=%s"
		params.append(field.split(".", 1)[1])
		select = "t.parent"
	elif field in ("tag", "tags"):
		col, table, extra, select = "t.tag", "`tabDMS Document Tag` t", "", "t.parent"
	elif field in ("cabinet", "cabinets"):
		col, table, extra, select = "t.cabinet", "`tabDMS Document Cabinet` t", "", "t.parent"
	elif field in DOC_FIELDS:
		col, table, extra, select = f"t.`{field}`", "`tabDMS Document` t", "", "t.name"
	else:
		frappe.throw(_("Unknown smart link field {0}").format(field))

	op = operator or "equals"
	if op == "equals":
		cond = f"{col} = %s"
		params.append(value)
	elif op == "iequals":
		cond = f"lower({col}) = lower(%s)"
		params.append(value)
	elif op in ("contains", "icontains"):
		cond = f"lower({col}) like lower(%s)" if op == "icontains" else f"{col} like %s"
		params.append(f"%{_like(value)}%")
	elif op == "startswith":
		cond = f"{col} like %s"
		params.append(f"{_like(value)}%")
	elif op == "endswith":
		cond = f"{col} like %s"
		params.append(f"%{_like(value)}")
	elif op == "in":
		values = [v.strip() for v in re.split(r"[,\n]", value) if v.strip()] or [""]
		cond = f"{col} in ({', '.join(['%s'] * len(values))})"
		params.extend(values)
	elif op in ("gt", "gte", "lt", "lte"):
		sym = {"gt": ">", "gte": ">=", "lt": "<", "lte": "<="}[op]
		cond = f"{col} {sym} %s"
		params.append(value)
	elif op == "regex":
		cond = f"{col} regexp %s"
		params.append(value)
	elif op == "isnull":
		truthy = value.lower() not in ("", "0", "false", "no")
		cond = f"({col} is null or {col} = '')" if truthy else f"({col} is not null and {col} != '')"
	else:
		frappe.throw(_("Unknown operator {0}").format(op))

	# extra params (metadata type) come before the condition params
	if extra:
		params = [params[0], *params[1:]]
		sql = f"select distinct {select} from {table} where 1=1 {extra} and {cond}"
	else:
		sql = f"select distinct {select} from {table} where {cond}"
	return frappe.db.sql_list(sql, params)


def get_web_links(document):
	doc = frappe.get_doc("DMS Document", document)
	ctx = get_document_context(doc)
	out = []
	for name in frappe.get_all("DMS Web Link", filters={"enabled": 1}, pluck="name"):
		link = frappe.get_cached_doc("DMS Web Link", name)
		if not _applies(link, doc.document_type):
			continue
		try:
			url = render(link.template, ctx).strip()
		except Exception as e:
			url, err = "", str(e)
		else:
			err = None
		out.append({"label": link.label, "url": url, "error": err})
	return out
