frappe.ui.form.on("DMS Index Template", {
	refresh(frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__("Rebuild index"), () =>
			frappe.call("edms.api.rebuild_index", { template: frm.doc.name }).then(() => frappe.show_alert({ message: __("Rebuild queued"), indicator: "green" }))
		);
		frm.add_custom_button(__("Browse"), () => frappe.set_route("dms", "indexes"));
	},
});
