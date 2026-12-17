"""Dynamic document indexes (equivalent of Mayan index templates / index instances).

An index template is a list of rows with a level; each row has a Jinja
expression. For every document the expressions are rendered top-down and a
tree of DMS Index Node records is maintained. Documents are linked to the
nodes of rows that have "link_documents" set.
"""

import frappe
from frappe.utils import cint

from edms.utils.templating import get_document_context, render

NODE = "DMS Index Node"
NODE_DOC = "DMS Index Node Document"


def get_templates_for(document_type):
	out = []
	for name in frappe.get_all("DMS Index Template", filters={"enabled": 1}, pluck="name"):
		tpl = frappe.get_cached_doc("DMS Index Template", name)
		types = [r.document_type for r in tpl.document_types]
		if not types or document_type in types:
			out.append(tpl)
	return out


def build_tree(rows):
	"""Return [(row, children)] from a flat list of rows with levels."""
	root = []
	stack = []  # (level, children_list)
	for row in rows:
		if not cint(row.enabled):
			continue
		level = max(cint(row.level), 1)
		node = (row, [])
		while stack and stack[-1][0] >= level:
			stack.pop()
		(stack[-1][1] if stack else root).append(node)
		stack.append((level, node[1]))
	return root


def index_document(document):
	"""(Re)build all index entries of one document."""
	remove_document(document)
	doc = frappe.get_doc("DMS Document", document)
	if doc.status != "Active":
		return
	ctx = get_document_context(doc)
	for tpl in get_templates_for(doc.document_type):
		root = get_root_node(tpl)
		_walk(tpl, ctx, build_tree(tpl.nodes), root, tpl.label, 1)


def _walk(tpl, ctx, tree, parent, parent_path, level):
	for row, children in tree:
		try:
			rendered = render(row.expression, ctx)
		except Exception:
			frappe.log_error(title=f"EDMS index template {tpl.name}: expression failed")
			continue
		for value in [v.strip() for v in rendered.split("\n") if v.strip()]:
			value = value[:140]
			path = f"{parent_path} / {value}"
			node = get_or_create_node(tpl.name, parent, value, level, path)
			if cint(row.link_documents):
				link_document(node, ctx.name)
			if children:
				_walk(tpl, ctx, children, node, path, level + 1)


def get_root_node(tpl):
	name = frappe.db.get_value(NODE, {"index_template": tpl.name, "template_level": 0}, "name")
	if name:
		if frappe.db.get_value(NODE, name, "node_value") != tpl.label:
			frappe.db.set_value(NODE, name, {"node_value": tpl.label, "full_path": tpl.label})
		return name
	node = frappe.get_doc(
		{
			"doctype": NODE,
			"node_value": tpl.label,
			"index_template": tpl.name,
			"template_level": 0,
			"full_path": tpl.label,
			"is_group": 1,
		}
	)
	node.insert(ignore_permissions=True)
	return node.name


def get_or_create_node(template, parent, value, level, path):
	name = frappe.db.get_value(
		NODE, {"index_template": template, "parent_dms_index_node": parent, "node_value": value}, "name"
	)
	if name:
		return name
	node = frappe.get_doc(
		{
			"doctype": NODE,
			"node_value": value,
			"index_template": template,
			"parent_dms_index_node": parent,
			"template_level": level,
			"full_path": path,
			"is_group": 1,
		}
	)
	node.insert(ignore_permissions=True)
	return node.name


def link_document(node, document):
	if frappe.db.exists(NODE_DOC, {"parent": node, "document": document}):
		return
	idx = cint(frappe.db.sql(f"select max(idx) from `tab{NODE_DOC}` where parent=%s", node)[0][0]) + 1
	row = frappe.get_doc(
		{
			"doctype": NODE_DOC,
			"parent": node,
			"parenttype": NODE,
			"parentfield": "documents",
			"idx": idx,
			"document": document,
			"document_label": frappe.db.get_value("DMS Document", document, "label"),
		}
	)
	row.name = frappe.generate_hash(length=12)
	row.db_insert()
	_update_count(node)


def _update_count(node):
	count = frappe.db.count(NODE_DOC, {"parent": node})
	frappe.db.set_value(NODE, node, "document_count", count, update_modified=False)


def remove_document(document):
	nodes = frappe.get_all(NODE_DOC, filters={"document": document}, pluck="parent")
	if not nodes:
		return
	frappe.db.delete(NODE_DOC, {"document": document})
	for node in set(nodes):
		_update_count(node)
		prune(node)


def prune(node):
	"""Delete empty nodes (no documents, no children) walking up the tree."""
	while node:
		values = frappe.db.get_value(NODE, node, ["parent_dms_index_node", "template_level", "document_count"], as_dict=True)
		if not values or cint(values.template_level) == 0 or cint(values.document_count):
			return
		if frappe.db.exists(NODE, {"parent_dms_index_node": node}):
			return
		frappe.delete_doc(NODE, node, ignore_permissions=True, force=True)
		node = values.parent_dms_index_node


def clear_template(template):
	names = frappe.get_all(NODE, filters={"index_template": template}, pluck="name")
	if names:
		frappe.db.delete(NODE_DOC, {"parent": ("in", names)})
		frappe.db.delete(NODE, {"index_template": template})
		_rebuild_nsm()


def _rebuild_nsm():
	from frappe.utils.nestedset import rebuild_tree

	try:
		rebuild_tree(NODE)
	except TypeError:  # older signature (doctype, parent_field)
		rebuild_tree(NODE, "parent_dms_index_node")


def rebuild_template(template):
	"""Background job: rebuild an index template from scratch."""
	clear_template(template)
	tpl = frappe.get_doc("DMS Index Template", template)
	if not cint(tpl.enabled):
		return
	types = [r.document_type for r in tpl.document_types]
	filters = {"status": "Active"}
	if types:
		filters["document_type"] = ("in", types)
	root = get_root_node(tpl)
	for name in frappe.get_all("DMS Document", filters=filters, pluck="name", order_by="creation asc"):
		ctx = get_document_context(name)
		_walk(tpl, ctx, build_tree(tpl.nodes), root, tpl.label, 1)
	frappe.db.commit()


def rebuild_all():
	for name in frappe.get_all("DMS Index Template", pluck="name"):
		rebuild_template(name)
