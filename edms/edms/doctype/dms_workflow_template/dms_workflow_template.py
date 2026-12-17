import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint


class DMSWorkflowTemplate(Document):
	def validate(self):
		states = [s.state_name for s in self.states]
		if len(states) != len(set(states)):
			frappe.throw(_("State names must be unique"))
		if self.states and not any(cint(s.initial) for s in self.states):
			self.states[0].initial = 1
		if sum(cint(s.initial) for s in self.states) > 1:
			frappe.throw(_("Only one initial state is allowed"))
		labels = set()
		for t in self.transitions:
			for st in (t.origin_state, t.destination_state):
				if st not in states:
					frappe.throw(_("Transition {0}: unknown state {1}").format(t.transition_label, st))
			labels.add(t.transition_label)
		for f in self.transition_fields:
			if f.transition not in labels:
				frappe.throw(_("Transition field {0}: unknown transition {1}").format(f.label, f.transition))
		for a in self.state_actions:
			if a.state not in states:
				frappe.throw(_("State action row {0}: unknown state {1}").format(a.idx, a.state))
		for e in self.escalations:
			if e.state not in states or e.transition not in labels:
				frappe.throw(_("Escalation row {0}: unknown state or transition").format(e.idx))

	def on_update(self):
		frappe.clear_cache(doctype="DMS Workflow Template")
