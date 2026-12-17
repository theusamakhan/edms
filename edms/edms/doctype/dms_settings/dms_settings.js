frappe.ui.form.on("DMS Settings", {
	refresh(frm) {
		frm.add_custom_button(__("Re-run OCR for documents without text"), () =>
			frappe.call("edms.api.reprocess_documents", { only_missing: 1 }).then((r) =>
				frappe.show_alert({ message: __("{0} document(s) queued", [r.message]), indicator: "green" })
			)
		);
		frm.add_custom_button(__("Re-run OCR for all documents"), () =>
			frappe.confirm(__("Re-extract the text of every document?"), () =>
				frappe.call("edms.api.reprocess_documents", { only_missing: 0 }).then((r) =>
					frappe.show_alert({ message: __("{0} document(s) queued", [r.message]), indicator: "green" })
				)
			)
		);
	},
});
