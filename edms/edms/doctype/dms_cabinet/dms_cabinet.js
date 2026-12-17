frappe.ui.form.on("DMS Cabinet", {
	refresh(frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__("Open in Documents app"), () => frappe.set_route("dms", "cabinet", frm.doc.name)).addClass("btn-primary");
	},
});
