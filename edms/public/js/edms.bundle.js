// Desk helpers for EDMS (loaded on every desk page)
frappe.provide("edms");

edms.open_in_app = function (name) {
	frappe.set_route("dms", "document", name);
};
