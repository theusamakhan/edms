frappe.listview_settings["DMS Tag"] = {
	formatters: {
		tag_name(value, df, doc) {
			return `<span style="background:${doc.color || "#F16021"};color:#fff;padding:2px 10px;border-radius:50px">${frappe.utils.escape_html(value)}</span>`;
		},
	},
	add_fields: ["color"],
};
