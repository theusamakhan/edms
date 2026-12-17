frappe.listview_settings["DMS Document"] = {
	add_fields: ["status", "checked_out", "document_type"],
	filters: [["status", "=", "Active"]],
	get_indicator(doc) {
		if (doc.status === "Trashed") return [__("Trashed"), "red", "status,=,Trashed"];
		if (doc.checked_out) return [__("Checked out"), "orange", "checked_out,=,1"];
		return [__("Active"), "green", "status,=,Active"];
	},
	onload(listview) {
		listview.page.add_inner_button(__("Open Documents app"), () => frappe.set_route("dms"));
	},
};
