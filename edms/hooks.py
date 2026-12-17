app_name = "edms"
app_title = "Document Management"
app_publisher = "DeliveryDevs"
app_description = "Electronic Document Management System (EDMS) for Frappe / ERPNext"
app_email = "erp@deliverydevs.com"
app_license = "mit"
required_apps = ["frappe"]

# Apps screen (Frappe v15+)
add_to_apps_screen = [
	{
		"name": "edms",
		"logo": "/assets/edms/images/edms-logo.svg",
		"title": "Documents",
		"route": "/app/dms",
		"has_permission": "edms.api.has_app_permission",
	}
]

app_include_js = "edms.bundle.js"
app_include_css = "edms.bundle.css"

after_install = "edms.install.after_install"
after_migrate = "edms.install.after_migrate"

doc_events = {
	"File": {
		"after_insert": "edms.events.file_after_insert",
	},
	"Communication": {
		"after_insert": "edms.events.communication_after_insert",
	},
}

scheduler_events = {
	"cron": {
		"*/5 * * * *": [
			"edms.tasks.poll_watch_folders",
			"edms.tasks.process_workflow_escalations",
		],
	},
	"hourly": [
		"edms.tasks.expire_checkouts",
		"edms.tasks.apply_retention_policies",
	],
	"daily": [
		"edms.tasks.prune_document_stubs",
	],
}

jinja = {
	"methods": ["edms.utils.templating.dms_sequence_next"],
	"filters": ["edms.utils.templating.dms_date"],
}

standard_queries = {}

# Global search
global_search_doctypes = {
	"Default": [
		{"doctype": "DMS Document", "index": 0},
	]
}
