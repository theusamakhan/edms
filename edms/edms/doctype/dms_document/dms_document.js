frappe.ui.form.on("DMS Document", {
	refresh(frm) {
		frm.add_custom_button(__("Open in Documents app"), () => edms.open_in_app(frm.doc.name)).addClass("btn-primary");
		if (!frm.is_new() && frm.doc.latest_file) {
			frm.add_custom_button(__("Download"), () =>
				window.open(`/api/method/edms.ui_api.file_download?document_file=${encodeURIComponent(frm.doc.latest_file)}`)
			);
			const url = `/api/method/edms.ui_api.file_inline?document_file=${encodeURIComponent(frm.doc.latest_file)}`;
			const mt = frm.doc.mimetype || "";
			let html = `<a href="${url}" target="_blank">${frappe.utils.escape_html(frm.doc.file_name || "")}</a>`;
			if (mt === "application/pdf") html = `<iframe src="${url}" style="width:100%;height:75vh;border:0"></iframe>`;
			else if (mt.startsWith("image/")) html = `<img src="/api/method/edms.ui_api.thumbnail?document_file=${encodeURIComponent(frm.doc.latest_file)}&width=1000" style="max-width:100%">`;
			frm.get_field("preview_html").$wrapper.html(html);
		}
		frm.set_df_property("files_html", "options", `<p class="text-muted">${__("Files, versions, workflows, links and signatures are managed in the Documents app.")}</p>`);
	},
});
