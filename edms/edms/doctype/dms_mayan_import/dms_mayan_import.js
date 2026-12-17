frappe.ui.form.on("DMS Mayan Import", {
	refresh(frm) {
		frm.add_custom_button(__("Start Import"), () =>
			frm.call("start_import").then(() => frappe.show_alert({ message: __("Import queued. Refresh to follow the log."), indicator: "green" }))
		).addClass("btn-primary");
		frappe.realtime.off("edms_mayan_import");
		frappe.realtime.on("edms_mayan_import", (d) => { frm.dashboard.set_headline(frappe.utils.escape_html(d.message)); });
	},
});
