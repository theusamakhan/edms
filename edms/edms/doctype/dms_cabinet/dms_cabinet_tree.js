frappe.treeview_settings["DMS Cabinet"] = {
	breadcrumb: "EDMS",
	title: __("Cabinets"),
	root_label: __("All Cabinets"),
	get_tree_root: false,
	fields: [{ fieldtype: "Data", fieldname: "cabinet_name", label: __("Label"), reqd: true }],
	ignore_fields: ["parent_dms_cabinet"],
};
