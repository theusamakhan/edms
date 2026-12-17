"""Document workflows: several workflows per document, states, transitions with
roles/conditions/extra fields, state actions and time based escalations."""

import json

import frappe
from frappe import _
from frappe.utils import add_to_date, cint, get_datetime, now_datetime

from edms.utils.templating import get_document_context, is_truthy, render

INSTANCE = "DMS Workflow Instance"


def get_templates_for(document_type, auto_launch_only=False):
	out = []
	for name in frappe.get_all("DMS Workflow Template", filters={"enabled": 1}, pluck="name"):
		tpl = frappe.get_cached_doc("DMS Workflow Template", name)
		if auto_launch_only and not cint(tpl.auto_launch):
			continue
		types = [r.document_type for r in tpl.document_types]
		if document_type in types:
			out.append(tpl)
	return out


def launch_workflows(document, auto_launch_only=True):
	doc_type = frappe.db.get_value("DMS Document", document, "document_type")
	for tpl in get_templates_for(doc_type, auto_launch_only=auto_launch_only):
		if not frappe.db.exists(INSTANCE, {"document": document, "workflow_template": tpl.name}):
			launch(document, tpl.name)


def get_state(tpl, state_name):
	for s in tpl.states:
		if s.state_name == state_name:
			return s


def launch(document, template, comment=None):
	tpl = frappe.get_doc("DMS Workflow Template", template)
	if frappe.db.exists(INSTANCE, {"document": document, "workflow_template": tpl.name}):
		frappe.throw(_("Workflow {0} is already running for this document").format(tpl.label))
	if not tpl.states:
		frappe.throw(_("Workflow {0} has no states").format(tpl.label))
	initial = next((s for s in tpl.states if cint(s.initial)), tpl.states[0])
	inst = frappe.get_doc(
		{
			"doctype": INSTANCE,
			"document": document,
			"workflow_template": tpl.name,
			"current_state": initial.state_name,
			"completion": cint(initial.completion),
			"state_entered_on": now_datetime(),
			"context": "{}",
		}
	)
	inst.append(
		"log",
		{
			"timestamp": now_datetime(),
			"user": frappe.session.user,
			"transition": _("Launched"),
			"origin_state": "",
			"destination_state": initial.state_name,
			"comment": comment,
		},
	)
	inst.insert(ignore_permissions=True)
	run_state_actions(tpl, inst, initial.state_name, "On Entry")
	return inst


def get_available_transitions(inst, user=None, doc_ctx=None):
	if isinstance(inst, str):
		inst = frappe.get_doc(INSTANCE, inst)
	user = user or frappe.session.user
	tpl = frappe.get_cached_doc("DMS Workflow Template", inst.workflow_template)
	roles = set(frappe.get_roles(user))
	out = []
	for t in tpl.transitions:
		if t.origin_state != inst.current_state:
			continue
		if t.allowed_role and t.allowed_role not in roles and user != "Administrator":
			continue
		if t.condition:
			doc_ctx = doc_ctx or get_document_context(inst.document)
			try:
				if not is_truthy(render(t.condition, doc_ctx, _wf_context(inst))):
					continue
			except Exception:
				continue
		fields = [f.as_dict() for f in tpl.transition_fields if f.transition == t.transition_label]
		out.append(
			{
				"transition": t.transition_label,
				"destination_state": t.destination_state,
				"fields": [
					{
						"fieldname": f.field_name,
						"label": f.label,
						"fieldtype": f.field_type or "Data",
						"reqd": cint(f.required),
						"options": f.options,
						"description": f.help_text,
					}
					for f in fields
				],
			}
		)
	return out


def _wf_context(inst):
	try:
		data = json.loads(inst.context or "{}")
	except Exception:
		data = {}
	return {
		"workflow": frappe._dict(
			template=inst.workflow_template,
			instance=inst.name,
			state=inst.current_state,
			completion=inst.completion,
			context=frappe._dict(data),
		)
	}


def do_transition(instance, transition, comment=None, data=None, ignore_permissions=False):
	inst = frappe.get_doc(INSTANCE, instance)
	tpl = frappe.get_doc("DMS Workflow Template", inst.workflow_template)

	if not ignore_permissions:
		frappe.get_doc("DMS Document", inst.document).check_permission("write")
		allowed = {t["transition"] for t in get_available_transitions(inst)}
		if transition not in allowed:
			frappe.throw(_("Transition {0} is not allowed").format(transition))

	t = next(
		(x for x in tpl.transitions if x.transition_label == transition and x.origin_state == inst.current_state),
		None,
	)
	if not t:
		frappe.throw(_("Transition {0} not valid from state {1}").format(transition, inst.current_state))

	if isinstance(data, str):
		data = json.loads(data or "{}")
	data = data or {}
	for f in tpl.transition_fields:
		if f.transition == transition and cint(f.required) and data.get(f.field_name) in (None, ""):
			frappe.throw(_("{0} is required").format(f.label))

	origin = inst.current_state
	run_state_actions(tpl, inst, origin, "On Exit")

	dest = get_state(tpl, t.destination_state)
	ctx = json.loads(inst.context or "{}")
	ctx.update(data)
	inst.current_state = t.destination_state
	inst.completion = cint(dest.completion) if dest else 0
	inst.state_entered_on = now_datetime()
	inst.context = json.dumps(ctx, default=str, indent=1)
	inst.append(
		"log",
		{
			"timestamp": now_datetime(),
			"user": frappe.session.user,
			"transition": transition,
			"origin_state": origin,
			"destination_state": t.destination_state,
			"comment": comment,
			"extra_data": json.dumps(data, default=str) if data else None,
		},
	)
	inst.save(ignore_permissions=True)

	frappe.get_doc("DMS Document", inst.document).add_comment(
		"Workflow",
		_("{0}: {1} &rarr; {2}{3}").format(
			tpl.label, origin, t.destination_state, (" &mdash; " + frappe.utils.escape_html(comment)) if comment else ""
		),
	)
	run_state_actions(tpl, inst, t.destination_state, "On Entry")
	return inst


# ---------------------------------------------------------------- actions
def run_state_actions(tpl, inst, state, when):
	for action in tpl.state_actions:
		if not cint(action.enabled) or action.state != state or (action.when or "On Entry") != when:
			continue
		try:
			doc_ctx = get_document_context(inst.document)
			extra = _wf_context(inst)
			if action.condition and not is_truthy(render(action.condition, doc_ctx, extra)):
				continue
			execute_action(action, inst.document, doc_ctx, extra)
		except Exception as e:
			frappe.log_error(title=f"EDMS workflow action failed: {tpl.name} / {action.action_type}")
			frappe.get_doc("DMS Document", inst.document).add_comment(
				"Info", _("Workflow action {0} failed: {1}").format(action.action_label or action.action_type, e)
			)


def execute_action(action, document, doc_ctx, extra):
	doc = frappe.get_doc("DMS Document", document)
	target = render(action.target, doc_ctx, extra).strip() if action.target else ""
	value = render(action.value, doc_ctx, extra) if action.value else ""
	kind = action.action_type
	changed = False

	if kind == "Add Tag":
		if target and target not in [t.tag for t in doc.tags]:
			if not frappe.db.exists("DMS Tag", target):
				frappe.get_doc({"doctype": "DMS Tag", "tag_name": target}).insert(ignore_permissions=True)
			doc.append("tags", {"tag": target})
			changed = True
	elif kind == "Remove Tag":
		doc.tags = [t for t in doc.tags if t.tag != target]
		changed = True
	elif kind == "Add to Cabinet":
		if target and target not in [c.cabinet for c in doc.cabinets]:
			doc.append("cabinets", {"cabinet": target})
			changed = True
	elif kind == "Remove from Cabinet":
		doc.cabinets = [c for c in doc.cabinets if c.cabinet != target]
		changed = True
	elif kind == "Set Metadata":
		row = next((m for m in doc.metadata if m.metadata_type == target), None)
		if row:
			row.value = value.strip()
		else:
			doc.append("metadata", {"metadata_type": target, "value": value.strip()})
		changed = True
	elif kind == "Set Label":
		doc.label = value.strip() or doc.label
		changed = True
	elif kind == "Set Description":
		doc.description = value
		changed = True
	elif kind == "Send Email":
		recipients = [r.strip() for r in target.replace(";", ",").split(",") if r.strip()]
		if recipients:
			attachments = []
			file_doc = frappe.db.get_value("DMS Document File", doc.latest_file, "file_doc") if doc.latest_file else None
			if file_doc:
				attachments.append({"fid": file_doc})
			frappe.sendmail(
				recipients=recipients,
				subject=render(action.subject, doc_ctx, extra) if action.subject else doc.label,
				message=value or _("Document {0}").format(doc.label),
				reference_doctype="DMS Document",
				reference_name=doc.name,
				attachments=attachments,
			)
	elif kind == "HTTP Request":
		import requests

		payload = json.loads(value) if value.strip() else {"document": dict(doc_ctx), **extra}
		requests.post(target, json=json.loads(json.dumps(payload, default=str)), timeout=20)
	elif kind == "Launch Workflow":
		if target and not frappe.db.exists(INSTANCE, {"document": doc.name, "workflow_template": target}):
			launch(doc.name, target)
	elif kind == "Trash Document":
		doc.trash()

	if changed:
		doc.flags.ignore_permissions = True
		doc.save()


# ---------------------------------------------------------------- escalations
def process_escalations():
	unit_map = {"minutes": "minutes", "hours": "hours", "days": "days", "weeks": "weeks"}
	templates = {}
	for name in frappe.get_all("DMS Workflow Template", filters={"enabled": 1}, pluck="name"):
		tpl = frappe.get_cached_doc("DMS Workflow Template", name)
		if any(cint(e.enabled) for e in tpl.escalations):
			templates[name] = tpl
	if not templates:
		return
	for inst in frappe.get_all(
		INSTANCE,
		filters={"workflow_template": ("in", list(templates))},
		fields=["name", "workflow_template", "current_state", "state_entered_on", "document"],
	):
		tpl = templates[inst.workflow_template]
		for esc in tpl.escalations:
			if not cint(esc.enabled) or esc.state != inst.current_state or not inst.state_entered_on:
				continue
			due = add_to_date(get_datetime(inst.state_entered_on), **{unit_map.get(esc.unit, "days"): cint(esc.amount)})
			if now_datetime() < due:
				continue
			try:
				if esc.condition:
					doc_ctx = get_document_context(inst.document)
					if not is_truthy(render(esc.condition, doc_ctx, _wf_context(frappe.get_doc(INSTANCE, inst.name)))):
						continue
				do_transition(inst.name, esc.transition, comment=esc.comment or _("Escalation"), ignore_permissions=True)
				frappe.db.commit()
			except Exception:
				frappe.db.rollback()
				frappe.log_error(title=f"EDMS workflow escalation failed: {inst.name}")
			break
