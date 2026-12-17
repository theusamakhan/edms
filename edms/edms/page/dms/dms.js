// EDMS — full screen Documents app (/app/dms)
frappe.pages["dms"].on_page_load = function (wrapper) {
	wrapper.edms = new EDMSApp(wrapper);
};
frappe.pages["dms"].on_page_show = function (wrapper) {
	wrapper.edms && wrapper.edms.show();
};

const EDMS_ICONS = {
	home: '<path d="M3 10.5 12 3l9 7.5V21a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z" fill="currentColor" stroke="none"/>',
	book: '<path d="M5 3h11a3 3 0 0 1 3 3v15H8a3 3 0 0 1-3-3z" fill="currentColor" stroke="none"/><path d="M8 7h8M8 11h6" stroke="#fff"/>',
	clock: '<circle cx="12" cy="12" r="10" fill="currentColor" stroke="none"/><path d="M12 6v6l4 2" stroke="#fff"/>',
	asterisk: '<path d="M12 3v18M4.2 7.5l15.6 9M4.2 16.5l15.6-9" stroke-width="3"/>',
	star: '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z" fill="currentColor" stroke="none"/>',
	trash: '<path d="M3 6h18M8 6V4h8v2M6 6l1 15h10l1-15" />',
	copy: '<rect x="8" y="8" width="13" height="13" rx="2" fill="currentColor" stroke="none"/><path d="M4 16V4h12"/>',
	upload: '<path d="M12 15V3M7 8l5-5 5 5M4 15v5h16v-5"/>',
	cabinet: '<rect x="2" y="3" width="8" height="7" fill="currentColor" stroke="none"/><rect x="14" y="3" width="8" height="5" fill="currentColor" stroke="none"/><rect x="14" y="11" width="8" height="5" fill="currentColor" stroke="none"/><path d="M6 10v9h8M6 13.5h8"/>',
	userlock: '<circle cx="9" cy="7" r="4" fill="currentColor" stroke="none"/><path d="M2 21a7 7 0 0 1 12-5" fill="currentColor"/><rect x="15" y="15" width="7" height="6" rx="1" fill="currentColor" stroke="none"/><path d="M16.5 15v-2a2 2 0 0 1 4 0v2"/>',
	list: '<path d="M9 6h12M9 12h12M9 18h12M4 6h.01M4 12h.01M4 18h.01" stroke-width="2.5"/>',
	tag: '<path d="M3 3h8l10 10-8 8L3 11z" fill="currentColor" stroke="none"/><circle cx="7.5" cy="7.5" r="1.5" fill="#fff" stroke="none"/>',
	plus: '<path d="M12 5v14M5 12h14"/>',
	settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 0 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 0 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 0 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 0 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>',
	chevron: '<path d="m6 9 6 6 6-6"/>',
	search: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
	searchplus: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3M11 8v6M8 11h6"/>',
	refresh: '<path d="M21 12a9 9 0 0 1-15.5 6.2L3 16M3 12a9 9 0 0 1 15.5-6.2L21 8M21 3v5h-5M3 21v-5h5"/>',
	user: '<circle cx="12" cy="12" r="10" fill="currentColor" stroke="none"/><circle cx="12" cy="10" r="3" fill="#fff" stroke="none"/><path d="M6.5 18.5a6 6 0 0 1 11 0" stroke="#fff"/>',
	grid: '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/>',
	eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3" fill="currentColor"/>',
	info: '<path d="M12 10v8M12 6h.01" stroke-width="3"/>',
	file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
	files: '<rect x="3" y="4" width="18" height="4" rx="1" fill="currentColor" stroke="none"/><rect x="3" y="10" width="18" height="4" rx="1" fill="currentColor" stroke="none"/><rect x="3" y="16" width="18" height="4" rx="1" fill="currentColor" stroke="none"/>',
	db: '<ellipse cx="12" cy="5" rx="9" ry="3" fill="currentColor"/><path d="M3 5v14c0 1.7 4 3 9 3s9-1.3 9-3V5M3 12c0 1.7 4 3 9 3s9-1.3 9-3"/>',
	comment: '<path d="M21 12a8 8 0 0 1-11.6 7.1L3 21l1.9-6.4A8 8 0 1 1 21 12z" fill="currentColor" stroke="none"/>',
	branch: '<circle cx="6" cy="5" r="2"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="7" r="2"/><path d="M6 7v10M18 9a6 6 0 0 1-6 6H6"/>',
	link: '<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>',
	external: '<path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
	sign: '<path d="M3 17c3-6 5-10 7-10 3 0-3 10 0 10 2 0 3-3 5-3s1 3 3 3h3M3 21h18"/>',
	flow: '<rect x="3" y="3" width="7" height="6" rx="1"/><rect x="14" y="15" width="7" height="6" rx="1"/><path d="M6.5 9v4a2 2 0 0 0 2 2H14"/>',
	text: '<path d="M4 6h16M4 12h16M4 18h10"/>',
	download: '<path d="M12 3v12M7 10l5 5 5-5M4 19h16"/>',
	lock: '<rect x="4" y="11" width="16" height="10" rx="2" fill="currentColor" stroke="none"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
	unlock: '<rect x="4" y="11" width="16" height="10" rx="2" fill="currentColor" stroke="none"/><path d="M8 11V7a4 4 0 0 1 7.8-1.2"/>',
	edit: '<path d="M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
	mail: '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 6-10 7L2 6"/>',
	restore: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8M3 3v5h5"/>',
	inbox: '<path d="M22 12h-6l-2 3h-4l-2-3H2"/><path d="M5.5 5h13L22 12v6a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-6z" fill="currentColor"/>',
	dots: '<circle cx="12" cy="5" r="1.5" fill="currentColor"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/><circle cx="12" cy="19" r="1.5" fill="currentColor"/>',
	bars: '<path d="M3 6h18M3 12h18M3 18h18"/>',
	desk: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
	shield: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" fill="currentColor" stroke="none"/>',
	ocr: '<path d="M3 7V5a2 2 0 0 1 2-2h2M17 3h2a2 2 0 0 1 2 2v2M21 17v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2M7 9h10M7 13h10M7 17h6"/>',
};
const ei = (name) =>
	`<svg class="ei" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${EDMS_ICONS[name] || EDMS_ICONS.file}</svg>`;
const esc = (s) => frappe.utils.escape_html(s == null ? "" : String(s));
const when = (d) => (d ? frappe.datetime.comment_when(d) : "");
const fmtdt = (d) => (d ? frappe.datetime.str_to_user(d) : "");
const fsize = (b) => (b ? (b > 1048576 ? (b / 1048576).toFixed(1) + " MB" : Math.max(1, Math.round(b / 1024)) + " KB") : "");
const STATE_COLORS = { Gray: "#6B7280", Blue: "#3B82F6", Green: "#10B981", Orange: "#F16021", Red: "#EF4444", Purple: "#8B5CF6", Yellow: "#F59E0B", Cyan: "#06B6D4", Pink: "#EC4899" };

class EDMSApp {
	constructor(wrapper) {
		this.wrapper = wrapper;
		this.list_state = {};
		this.$root = $('<div class="edms-root"></div>').appendTo($(wrapper));
		frappe.router.on("change", () => {
			const r = frappe.get_route();
			if (r[0] === "dms") this.route();
			else $("body").removeClass("edms-fullscreen");
		});
		this.call("edms.ui_api.get_boot").then((boot) => {
			this.boot = boot;
			this.render_shell();
			this.route();
		});
		$(document).on("click.edms", (e) => {
			if (!$(e.target).closest(".edms-dropdown").length) this.$root.find(".edms-dropdown").removeClass("open");
		});
	}

	show() {
		$("body").addClass("edms-fullscreen");
		if (this.boot) this.route();
	}

	call(method, args, opts = {}) {
		return frappe.call({ method, args, freeze: opts.freeze, freeze_message: opts.freeze_message }).then((r) => r.message);
	}

	go(...parts) {
		frappe.set_route("dms", ...parts.filter((p) => p !== undefined && p !== null && p !== ""));
	}

	// ------------------------------------------------------------ shell
	menu_config() {
		const m = [
			{ label: __("Documents"), icon: "book", key: "documents", children: [
				[__("Recently accessed"), "clock", "documents/accessed"],
				[__("Recently created"), "asterisk", "documents/recent"],
				[__("Favorites"), "star", "documents/favorites"],
				[__("All documents"), "book", "documents/all"],
				[__("Trash can"), "trash", "documents/trash"],
				[__("Duplicates"), "copy", "documents/duplicates"],
				...(this.boot.can_create ? [[__("New document"), "upload", "new"]] : []),
			] },
			{ label: __("Cabinets"), icon: "cabinet", key: "cabinets", children: [
				[__("All"), "list", "cabinets"],
				[__("Create cabinet"), "plus", "cabinets/new"],
			] },
			{ label: __("Checkouts"), icon: "userlock", route: "checkouts", small: true },
			{ label: __("Indexes"), icon: "list", route: "indexes", small: true },
			{ label: __("Document types"), icon: "files", route: "types", small: true },
			{ label: __("Tags"), icon: "tag", key: "tags", children: [
				[__("All"), "list", "tags"],
				[__("Create new tag"), "plus", "tags/new"],
			] },
		];
		if (this.boot.is_manager) {
			m.push({ label: __("Setup"), icon: "settings", key: "setup", children: [
				[__("Document types"), "files", "desk:DMS Document Type"],
				[__("Metadata types"), "db", "desk:DMS Metadata Type"],
				[__("Workflows"), "flow", "desk:DMS Workflow Template"],
				[__("Index templates"), "list", "desk:DMS Index Template"],
				[__("Smart links"), "link", "desk:DMS Smart Link"],
				[__("Web links"), "external", "desk:DMS Web Link"],
				[__("Sources"), "upload", "desk:DMS Source"],
				[__("Sequences"), "list", "desk:DMS Sequence"],
				[__("Announcements"), "comment", "desk:DMS Announcement"],
				[__("Users & roles"), "shield", "desk:User"],
				[__("Settings"), "settings", "desk:DMS Settings"],
				[__("Import from Mayan"), "download", "desk:DMS Mayan Import"],
			] });
		}
		return m;
	}

	render_shell() {
		const b = this.boot;
		const menu = this.menu_config()
			.map((g) => {
				if (!g.children)
					return `<a class="edms-menu-item small" data-route="${g.route}">${ei(g.icon)}<span>${esc(g.label)}</span></a>`;
				return `<a class="edms-menu-item" data-toggle="${g.key}">${ei(g.icon)}<span>${esc(g.label)}</span><span class="edms-caret">${ei("chevron")}</span></a>
				<div class="edms-submenu" data-group="${g.key}">${g.children
					.map((c) => `<a data-route="${c[2]}">${ei(c[1])}<span>${esc(c[0])}</span></a>`)
					.join("")}</div>`;
			})
			.join("");
		this.$root.html(`
			<div class="edms-topbar">
				<a class="edms-hamburger" style="font-size:22px;color:var(--fi-charcoal-800)">${ei("bars")}</a>
				<div class="edms-brand"><img src="${esc(b.brand_logo)}" alt=""><span class="edms-brand-name">${esc(b.brand_name)}</span></div>
				<select class="edms-search-select">
					<option value="document">${__("Document")}</option>
					<option value="content">${__("Document content")}</option>
					<option value="cabinet">${__("Cabinet")}</option>
					<option value="tag">${__("Tag")}</option>
				</select>
				<input class="edms-search-input" type="text" placeholder="${__("Search terms")}">
				<button class="edms-btn edms-btn-primary edms-btn-search" data-action="search">${ei("search")} ${__("Search")}</button>
				<button class="edms-btn edms-btn-primary edms-btn-search" data-action="advanced">${ei("searchplus")} ${__("Advanced")}</button>
				<div class="edms-topbar-right">
					<a data-action="refresh" title="${__("Refresh")}">${ei("refresh")}</a>
					${b.is_manager ? `<div class="edms-dropdown"><a data-action="dd">${ei("settings")}<span style="font-size:12px">${ei("chevron")}</span></a>
						<div class="edms-dropdown-menu"><div class="hdr">${__("System")}</div>
						<a data-desk="DMS Settings">${ei("settings")} ${__("Settings")}</a>
						<a data-desk="DMS Mayan Import">${ei("download")} ${__("Import from Mayan")}</a>
						<a data-rebuild="1">${ei("list")} ${__("Rebuild indexes")}</a>
						<a data-reocr="1">${ei("ocr")} ${__("Re-run OCR (documents without text)")}</a>
						<a data-desk="Error Log">${ei("info")} ${__("Error log")}</a></div></div>` : ""}
					<div class="edms-dropdown"><a data-action="dd">${ei("user")}<span style="font-size:12px">${ei("chevron")}</span></a>
						<div class="edms-dropdown-menu"><div class="hdr">${esc(b.full_name)}</div>
						<a data-href="/app/user/${encodeURIComponent(b.user)}">${ei("user")} ${__("My profile")}</a>
						<a data-href="/app">${ei("desk")} ${__("Switch to Desk")}</a>
						<hr><a data-action="logout">${ei("external")} ${__("Log out")}</a></div></div>
				</div>
			</div>
			<div class="edms-body">
				<div class="edms-sidebar"><div class="edms-menu">${menu}</div>
					<div class="edms-sidebar-footer">${esc(b.footer_text || "")}</div></div>
				<div class="edms-main"></div>
			</div>`);
		this.$main = this.$root.find(".edms-main");
		const $r = this.$root;
		$r.on("click", "[data-toggle]", (e) => {
			const key = $(e.currentTarget).attr("data-toggle");
			$(e.currentTarget).toggleClass("open");
			$r.find(`.edms-submenu[data-group="${key}"]`).toggleClass("open");
		});
		$r.on("click", ".edms-sidebar [data-route]", (e) => {
			const route = $(e.currentTarget).attr("data-route");
			$r.removeClass("sidebar-open");
			if (route.startsWith("desk:")) {
				const dt = route.slice(5);
				return ["DMS Settings", "DMS Mayan Import"].includes(dt) ? frappe.set_route("Form", dt) : frappe.set_route("List", dt);
			}
			this.go(...route.split("/"));
		});
		$r.on("click", ".edms-brand", () => this.go("home"));
		$r.on("click", ".edms-hamburger", () => $r.toggleClass("sidebar-open"));
		$r.on("click", '[data-action="dd"]', (e) => {
			const $d = $(e.currentTarget).closest(".edms-dropdown");
			const open = $d.hasClass("open");
			$r.find(".edms-dropdown").removeClass("open");
			$d.toggleClass("open", !open);
		});
		$r.on("click", "[data-desk]", (e) => {
			const dt = $(e.currentTarget).attr("data-desk");
			["DMS Settings", "DMS Mayan Import"].includes(dt) ? frappe.set_route("Form", dt) : frappe.set_route("List", dt);
		});
		$r.on("click", "[data-href]", (e) => (window.location.href = $(e.currentTarget).attr("data-href")));
		$r.on("click", "[data-rebuild]", () =>
			this.call("edms.api.rebuild_index").then(() => frappe.show_alert({ message: __("Index rebuild queued"), indicator: "green" }))
		);
		$r.on("click", "[data-reocr]", () =>
			this.call("edms.api.reprocess_documents", { only_missing: 1 }).then((n) =>
				frappe.show_alert({ message: __("{0} document(s) queued for OCR", [n]), indicator: "green" })
			)
		);
		$r.on("click", '[data-action="logout"]', () => frappe.app.logout());
		$r.on("click", '[data-action="refresh"]', () => this.route());
		$r.on("click", '[data-action="search"]', () => this.do_search());
		// Note: a jQuery handler must not return false (it would cancel every keystroke).
		$r.on("keydown", ".edms-search-input", (e) => {
			if (e.key === "Enter") {
				e.preventDefault();
				this.do_search();
			}
		});
		$r.on("click", '[data-action="advanced"]', () => this.advanced_search());
		$r.on("click", "a[data-doc]", (e) => {
			e.preventDefault();
			this.go("document", $(e.currentTarget).attr("data-doc"));
		});
	}

	set_active(route) {
		const $r = this.$root;
		$r.find(".edms-sidebar [data-route]").removeClass("active");
		const $a = $r.find(`.edms-submenu [data-route="${route}"]`).addClass("active");
		if ($a.length) {
			const $sub = $a.closest(".edms-submenu");
			if (!$sub.hasClass("open")) {
				$sub.addClass("open");
				$r.find(`[data-toggle="${$sub.attr("data-group")}"]`).addClass("open");
			}
		}
	}

	title(icon, text, actions = "") {
		return `<div class="edms-page-title">${ei(icon)}<span>${text}</span><div class="edms-title-actions">${actions}</div></div>`;
	}

	// ------------------------------------------------------------ router
	route() {
		if (!this.boot) return;
		$("body").addClass("edms-fullscreen");
		const parts = frappe.get_route().slice(1).map((p) => decodeURIComponent(p));
		const [view, a, b] = parts;
		this.$main.scrollTop(0);
		this.set_active(parts.slice(0, 2).join("/") || "home");
		switch (view) {
			case undefined:
			case "home":
				return this.render_home();
			case "documents":
				return this.render_doc_list({ view: a || "all" });
			case "document":
				return this.render_document(a, b || "preview");
			case "new":
				return this.render_upload();
			case "cabinets":
				return a === "new" ? this.new_cabinet() || this.render_cabinets() : this.render_cabinets();
			case "cabinet":
				return this.render_cabinet(a);
			case "tags":
				if (a === "new") this.new_tag();
				return this.render_tags();
			case "tag":
				return this.render_doc_list({ view: "all", tag: a });
			case "type":
				return this.render_doc_list({ view: "all", document_type: a });
			case "types":
				return this.render_types();
			case "indexes":
				return this.render_index(null);
			case "index":
				return this.render_index(a);
			case "checkouts":
				return this.render_checkouts();
			case "search":
				return this.render_doc_list({ view: "all", ...(this.search_opts || {}) });
			default:
				return this.render_home();
		}
	}

	do_search() {
		const q = this.$root.find(".edms-search-input").val().trim();
		const kind = this.$root.find(".edms-search-select").val();
		if (!q) return;
		if (kind === "cabinet") return this.go("cabinets") || setTimeout(() => this.filter_table(q), 400);
		if (kind === "tag") return this.go("tags") || setTimeout(() => this.filter_table(q), 400);
		this.search_opts = { search: q };
		this.list_state = {};
		frappe.get_route()[1] === "search" ? this.route() : this.go("search");
	}

	filter_table(q) {
		q = q.toLowerCase();
		this.$main.find(".edms-table tbody tr").each((_, tr) => $(tr).toggle($(tr).text().toLowerCase().includes(q)));
	}

	advanced_search() {
		const d = new frappe.ui.Dialog({
			title: __("Advanced search"),
			fields: [
				{ fieldname: "search", fieldtype: "Data", label: __("Label, content, file name or metadata contains") },
				{ fieldname: "document_type", fieldtype: "Link", options: "DMS Document Type", label: __("Document type") },
				{ fieldtype: "Column Break" },
				{ fieldname: "cabinet", fieldtype: "Link", options: "DMS Cabinet", label: __("Cabinet") },
				{ fieldname: "tag", fieldtype: "Link", options: "DMS Tag", label: __("Tag") },
			],
			primary_action_label: __("Search"),
			primary_action: (v) => {
				d.hide();
				this.search_opts = Object.fromEntries(Object.entries(v).filter(([, x]) => x));
				this.list_state = {};
				frappe.get_route()[1] === "search" ? this.route() : this.go("search");
			},
		});
		d.$wrapper.addClass("edms-modal");
		d.show();
	}

	// ------------------------------------------------------------ home
	render_home() {
		this.$main.html(this.title("home", __("Home")) + `<div class="edms-muted">${__("Loading…")}</div>`);
		this.call("edms.api.get_home_data").then((d) => {
			const rows = (list, key) =>
				list.length
					? list.map((x) => `<div class="edms-card-row"><span class="when">${when(x[key] || x.creation)}</span><a data-doc="${esc(x.name)}">${esc(x.label)}</a></div>`).join("")
					: "";
			const card = (icon, label, list, key, more, empty) => `
				<div class="edms-card"><div class="edms-card-head">${ei(icon)}<b>${label}</b></div>
				<div class="edms-card-body">${rows(list, key) || `<div class="edms-empty">${ei("inbox")}${empty}<br><br>
					<button class="edms-btn edms-btn-outline" data-go="documents/all">${__("Browse documents")}</button></div>`}</div>
				<div class="edms-card-foot"><a data-go="${more}">${__("View details")}</a><a data-go="${more}">${ei("external")}</a></div></div>`;
			const stat = (icon, label, value, go) => `
				<div class="edms-card"><div class="edms-card-head" style="border:0;cursor:pointer" data-go="${go}">${ei(icon)}<b>${label}</b><span class="edms-stat">${value}</span></div></div>`;
			const ann = d.announcements.map((a) => `<div class="edms-announcement"><b>${esc(a.label)}</b><div>${a.text || ""}</div></div>`).join("");
			this.$main.html(
				this.title("home", __("Home"), d.can_create ? `<button class="edms-btn edms-btn-primary" data-go="new">${ei("upload")} ${__("New document")}</button>` : "") +
				ann +
				`<div class="edms-subtitle">${__("User dashboard")}</div>
				<div class="edms-panel" style="margin-bottom:20px"><div class="edms-cards">
					${card("clock", __("Recently accessed"), d.recently_accessed, "viewed_on", "documents/accessed", __("You have not accessed any documents yet."))}
					${card("asterisk", __("Recently created"), d.recently_created, "creation", "documents/recent", __("No documents have been created yet."))}
					${card("star", __("Favorites"), d.favorites, "creation", "documents/favorites", __("You have not marked any documents as favorites yet."))}
				</div></div>
				<div class="edms-subtitle">${__("Statistics")}</div>
				<div class="edms-panel"><div class="edms-cards">
					${stat("book", __("Total documents"), d.stats.total, "documents/all")}
					${stat("userlock", __("Checked out"), d.stats.checked_out, "checkouts")}
					${stat("flow", __("Open workflows"), d.stats.pending_workflows, "documents/all")}
					${stat("trash", __("In trash can"), d.stats.trashed, "documents/trash")}
				</div></div>`
			);
			this.$main.find("[data-go]").on("click", (e) => this.go(...$(e.currentTarget).attr("data-go").split("/")));
		});
	}

	// ------------------------------------------------------------ document list
	render_doc_list(opts) {
		const key = JSON.stringify(opts);
		if (this.list_key !== key) {
			this.list_key = key;
			this.list_state = { page: 1, page_length: 30, sort: opts.view === "recent" ? "creation desc" : opts.view === "duplicates" ? "checksum asc" : "creation desc", grid: this.list_state.grid !== false, filter_text: "", selected: new Set() };
		}
		const st = this.list_state;
		const titles = {
			all: [__("All documents"), "book"], recent: [__("Recently created"), "asterisk"], accessed: [__("Recently accessed"), "clock"],
			favorites: [__("Favorites"), "star"], trash: [__("Trash can"), "trash"], duplicates: [__("Duplicated documents"), "copy"],
		};
		let [title, icon] = titles[opts.view] || titles.all;
		if (opts.tag) [title, icon] = [__("Documents with tag: {0}", [esc(opts.tag)]), "tag"];
		if (opts.document_type) [title, icon] = [__("Documents of type: {0}", [esc(opts.document_type)]), "files"];
		if (frappe.get_route()[1] === "search")
			[title, icon] = [opts.search ? __("Search results for: {0}", [esc(opts.search)]) : __("Search results"), "search"];

		const args = { ...opts, page: st.page, page_length: st.page_length, sort: st.sort, filter_text: st.filter_text };
		const seq = (this._list_seq = (this._list_seq || 0) + 1);
		this.call("edms.ui_api.list_documents", args).then((r) => {
			if (seq !== this._list_seq) return; // a newer search is running
			const pages = Math.max(1, Math.ceil(r.total / st.page_length));
			const from = r.total ? (st.page - 1) * st.page_length + 1 : 0;
			const to = Math.min(st.page * st.page_length, r.total);
			let pager = `<button data-page="${st.page - 1}" ${st.page <= 1 ? "disabled" : ""}>&laquo;</button>`;
			for (let p = Math.max(1, st.page - 3); p <= Math.min(pages, st.page + 3); p++)
				pager += `<button data-page="${p}" class="${p === st.page ? "active" : ""}">${p}</button>`;
			pager += `<button data-page="${st.page + 1}" ${st.page >= pages ? "disabled" : ""}>&raquo;</button>`;
			const trash = opts.view === "trash";
			const bulk = trash
				? `<button class="edms-btn edms-btn-dark edms-btn-sm" data-bulk="restore">${ei("restore")} ${__("Restore")}</button>
				   <button class="edms-btn edms-btn-danger edms-btn-sm" data-bulk="delete">${ei("trash")} ${__("Delete")}</button>`
				: `<button class="edms-btn edms-btn-dark edms-btn-sm" data-bulk="download">${ei("download")} ${__("Download")}</button>
				   <button class="edms-btn edms-btn-dark edms-btn-sm" data-bulk="tag">${ei("tag")} ${__("Attach tag")}</button>
				   <button class="edms-btn edms-btn-dark edms-btn-sm" data-bulk="cabinet">${ei("cabinet")} ${__("Add to cabinet")}</button>
				   <button class="edms-btn edms-btn-danger edms-btn-sm" data-bulk="trash">${ei("trash")} ${__("Move to trash")}</button>`;
			const actions = trash && this.boot.is_manager && r.total ? `<button class="edms-btn edms-btn-danger" data-empty-trash>${ei("trash")} ${__("Empty trash")}</button>` : "";
			this.$main.html(
				this.title(icon, title, actions) +
				`<div class="edms-subtitle">${__("Total ({0} - {1} out of {2}) (Page {3} of {4})", [from, to, r.total, st.page, pages])}</div>
				<div class="edms-toolbar">
					<label class="edms-check"><input type="checkbox" class="edms-select-all"></label>
					<div class="edms-pager">${pager}</div>
					<input type="text" class="edms-filter" placeholder="${__("Filter terms (searches inside documents)")}" value="${esc(st.filter_text)}">
					<button class="edms-btn edms-btn-dark edms-btn-square edms-toggle-view" title="${__("Toggle view")}">${ei(st.grid ? "list" : "grid")}</button>
					<select class="edms-sort">
						${[["creation desc", __("Newest first")], ["creation asc", __("Oldest first")], ["label asc", __("Label A-Z")], ["label desc", __("Label Z-A")], ["modified desc", __("Recently modified")], ["document_type asc", __("Document type")]]
							.map(([v, l]) => `<option value="${v}" ${v === st.sort ? "selected" : ""}>${l}</option>`).join("")}
					</select>
					<div class="edms-bulk">${bulk}</div>
					<div class="edms-hint">${__("Select items to activate bulk actions. Use Shift + click to select many.")}</div>
				</div>
				<div class="edms-panel">${r.documents.length ? (st.grid ? this.grid_html(r.documents) : this.table_html(r.documents)) : `<div class="edms-empty">${ei("inbox")}${__("No results")}</div>`}</div>`
			);
			this.bind_list(opts, r.documents);
		});
	}

	grid_html(docs) {
		const sel = this.list_state.selected;
		return `<div class="edms-grid">${docs
			.map((d) => {
				const meta = d.metadata.filter((m) => m.value).map((m) => `<div><b>${esc(m.label)}:</b> ${esc(m.value)}</div>`).join("");
				const thumb = d.thumbnail
					? `<img loading="lazy" src="${d.thumbnail}" onerror="this.outerHTML='${ei("clock").replace(/"/g, "&quot;")}'">`
					: ei(d.latest_file ? "file" : "clock");
				return `<div class="edms-doc-card ${sel.has(d.name) ? "selected" : ""}" data-name="${esc(d.name)}">
					<div class="title"><input type="checkbox" class="edms-sel" ${sel.has(d.name) ? "checked" : ""}><a data-doc="${esc(d.name)}" title="${esc(d.label)}">${esc(d.label)}</a></div>
					<div class="edms-thumb" data-open="${esc(d.name)}">${thumb}</div>
					<div class="facts"><div><b>${__("Type")}:</b> ${esc(d.document_type)}</div>
						<div><b>${__("Pages")}:</b> ${d.page_count || 0}</div>
						<div><b>${__("Created")}:</b> ${when(d.creation)}</div>${meta}
						${d.checked_out ? `<span class="edms-badge edms-badge-orange">${__("Checked out")}</span>` : ""}</div>
					<div class="cabs">${d.cabinets.map(esc).join("<br>")}</div>
					<div>${d.tags.map((t) => `<span class="edms-badge" style="background:${esc(t.color)}">${esc(t.tag)}</span>`).join("")}</div>
				</div>`;
			})
			.join("")}</div>`;
	}

	table_html(docs) {
		const sel = this.list_state.selected;
		return `<table class="edms-table"><thead><tr><th></th><th>${__("Label")}</th><th>${__("Type")}</th><th>${__("Pages")}</th><th>${__("Size")}</th><th>${__("Created")}</th><th>${__("Cabinets")}</th><th>${__("Tags")}</th></tr></thead><tbody>
			${docs.map((d) => `<tr data-name="${esc(d.name)}"><td><input type="checkbox" class="edms-sel" ${sel.has(d.name) ? "checked" : ""}></td>
				<td><a data-doc="${esc(d.name)}">${esc(d.label)}</a></td><td>${esc(d.document_type)}</td><td>${d.page_count || 0}</td>
				<td>${fsize(d.file_size)}</td><td>${when(d.creation)}</td><td>${d.cabinets.map(esc).join("<br>")}</td>
				<td>${d.tags.map((t) => `<span class="edms-badge" style="background:${esc(t.color)}">${esc(t.tag)}</span>`).join("")}</td></tr>`).join("")}
		</tbody></table>`;
	}

	bind_list(opts, docs) {
		const st = this.list_state;
		const $m = this.$main;
		const refresh = () => this.render_doc_list(opts);
		const update_bulk = () => {
			$m.find(".edms-bulk").toggleClass("show", st.selected.size > 0);
			$m.find(".edms-hint").text(st.selected.size ? __("{0} selected", [st.selected.size]) : __("Select items to activate bulk actions. Use Shift + click to select many."));
		};
		update_bulk();
		$m.find("[data-page]").on("click", (e) => { st.page = parseInt($(e.currentTarget).attr("data-page")); refresh(); });
		const apply_filter = (v) => { clearTimeout(this._filter_timer); st.filter_text = v.trim(); st.page = 1; st.refocus = true; refresh(); };
		$m.find(".edms-filter")
			.on("input", (e) => { clearTimeout(this._filter_timer); const v = e.target.value; this._filter_timer = setTimeout(() => apply_filter(v), 350); })
			.on("keydown", (e) => { if (e.key === "Enter") apply_filter(e.target.value); });
		if (st.refocus) {
			st.refocus = false;
			const el = $m.find(".edms-filter")[0];
			if (el) { el.focus(); el.setSelectionRange(el.value.length, el.value.length); }
		}
		$m.find(".edms-sort").on("change", (e) => { st.sort = e.target.value; refresh(); });
		$m.find(".edms-toggle-view").on("click", () => { st.grid = !st.grid; refresh(); });
		$m.find("[data-open]").on("click", (e) => this.go("document", $(e.currentTarget).attr("data-open")));
		let last = null;
		const names = docs.map((d) => d.name);
		$m.find(".edms-sel").on("click", (e) => {
			const name = $(e.target).closest("[data-name]").attr("data-name");
			const idx = names.indexOf(name);
			const on = e.target.checked;
			const range = e.shiftKey && last !== null ? names.slice(Math.min(last, idx), Math.max(last, idx) + 1) : [name];
			range.forEach((n) => {
				on ? st.selected.add(n) : st.selected.delete(n);
				const $el = $m.find(`[data-name="${CSS.escape(n)}"]`);
				$el.find(".edms-sel").prop("checked", on);
				$el.toggleClass("selected", on);
			});
			last = idx;
			update_bulk();
		});
		$m.find(".edms-select-all").on("change", (e) => {
			names.forEach((n) => (e.target.checked ? st.selected.add(n) : st.selected.delete(n)));
			$m.find(".edms-sel").prop("checked", e.target.checked);
			$m.find(".edms-doc-card").toggleClass("selected", e.target.checked);
			update_bulk();
		});
		$m.find("[data-empty-trash]").on("click", () =>
			frappe.confirm(__("Permanently delete all documents in the trash can?"), () =>
				this.call("edms.api.empty_trash", {}, { freeze: true }).then(refresh)
			)
		);
		$m.find("[data-bulk]").on("click", (e) => {
			const docs_sel = JSON.stringify([...st.selected]);
			const done = () => { st.selected.clear(); refresh(); };
			const action = $(e.currentTarget).attr("data-bulk");
			if (action === "download") window.open(`/api/method/edms.api.download_documents?documents=${encodeURIComponent(docs_sel)}`);
			else if (action === "trash") frappe.confirm(__("Move {0} document(s) to the trash can?", [st.selected.size]), () => this.call("edms.api.trash_documents", { documents: docs_sel }).then(done));
			else if (action === "restore") this.call("edms.api.restore_documents", { documents: docs_sel }).then(done);
			else if (action === "delete") frappe.confirm(__("Permanently delete {0} document(s)?", [st.selected.size]), () => this.call("edms.api.delete_documents", { documents: docs_sel }).then(done));
			else if (action === "tag" || action === "cabinet") {
				const dt = action === "tag" ? "DMS Tag" : "DMS Cabinet";
				const d = new frappe.ui.Dialog({
					title: action === "tag" ? __("Attach tag") : __("Add to cabinet"),
					fields: [{ fieldname: "value", fieldtype: "Link", options: dt, reqd: 1, label: __(dt.replace("DMS ", "")) }],
					primary_action_label: __("Apply"),
					primary_action: (v) => {
						d.hide();
						this.call("edms.api.bulk_add", { documents: docs_sel, [action === "tag" ? "tags" : "cabinets"]: JSON.stringify([v.value]) }, { freeze: true }).then(done);
					},
				});
				d.$wrapper.addClass("edms-modal");
				d.show();
			}
		});
	}

	// ------------------------------------------------------------ document view
	doc_tabs() {
		return [
			["cabinets", __("Cabinets"), "cabinet"], ["checkout", __("Check in/out"), "userlock"], ["comments", __("Comments"), "comment"],
			["content", __("Content (OCR)"), "ocr"], ["duplicates", __("Duplicates"), "copy"], ["events", __("Events"), "list"],
			["files", __("Files"), "files"], ["indexes", __("Indexes"), "list"], ["metadata", __("Metadata"), "db"],
			["preview", __("Preview"), "eye"], ["properties", __("Properties"), "info"], ["signatures", __("Signature captures"), "sign"],
			["smart_links", __("Smart links"), "link"], ["tags", __("Tags"), "tag"], ["versions", __("Versions"), "branch"],
			["web_links", __("Web links"), "external"], ["workflows", __("Workflows"), "flow"],
		];
	}

	render_document(name, tab, reload = true) {
		const go = () => this._render_document(tab);
		if (!reload && this.cur && this.cur.doc.name === name) return go();
		if (!this.cur || this.cur.doc.name !== name) this.call("edms.ui_api.log_view", { document: name });
		this.call("edms.ui_api.get_document_view", { document: name }).then((data) => {
			this.cur = data;
			go();
		});
	}

	reload_doc(tab) {
		const r = frappe.get_route();
		this.render_document(this.cur.doc.name, tab || r[3] || "preview");
	}

	_render_document(tab) {
		const { doc, panel } = this.cur;
		const tabs = this.doc_tabs();
		const tlabel = (tabs.find((t) => t[0] === tab) || tabs[9])[1];
		const ticon = (tabs.find((t) => t[0] === tab) || tabs[9])[2];
		const w = panel.can_write;
		const actions = `<div class="edms-dropdown"><button class="edms-btn edms-btn-danger" data-action="dd">${__("Actions")} &#9662;</button>
			<div class="edms-dropdown-menu"><div class="hdr">${__("Document")}</div>
			<a data-act="download">${ei("download")} ${__("Download")}</a>
			<a data-act="favorite">${ei("star")} ${panel.is_favorite ? __("Remove from favorites") : __("Add to favorites")}</a>
			${w ? `<a data-act="edit">${ei("edit")} ${__("Edit properties")}</a>
			<a data-act="type">${ei("files")} ${__("Change type")}</a>
			<a data-act="upload">${ei("upload")} ${__("Upload new file")}</a>
			<a data-act="checkout">${ei(doc.checked_out ? "unlock" : "lock")} ${doc.checked_out ? __("Check in") : __("Check out")}</a>
			<a data-act="ocr">${ei("ocr")} ${__("Submit for OCR / parsing")}</a>
			<a data-act="signature">${ei("sign")} ${__("Capture signature")}</a>` : ""}
			<a data-act="email">${ei("mail")} ${__("Send by e-mail")}</a>
			<a data-act="desk">${ei("desk")} ${__("Open in Desk")}</a><hr>
			${w ? (doc.status === "Trashed"
				? `<a data-act="restore">${ei("restore")} ${__("Restore")}</a>${panel.is_manager ? `<a data-act="delete">${ei("trash")} ${__("Delete permanently")}</a>` : ""}`
				: `<a data-act="trash">${ei("trash")} ${__("Move to trash")}</a>`) : ""}
			</div></div>`;
		const nav = tabs.map((t) => `<a data-tab="${t[0]}" class="${t[0] === tab ? "active" : ""}">${ei(t[2])} ${t[1]}</a>`).join("");
		const status = doc.status === "Trashed" ? ` <span class="edms-badge edms-badge-red">${__("Trashed")}</span>` : "";
		const co = doc.checked_out ? ` <span class="edms-badge edms-badge-orange">${__("Checked out")}</span>` : "";
		this.$main.html(`
			<div class="edms-docview"><div class="edms-docview-main">
				${this.title(ticon, `${tlabel} ${__("of document")}: ${esc(doc.label)}${status}${co}`)}
				<div class="edms-doc-tab"></div></div>
			<div class="edms-docnav"><div class="edms-actions-wrap">${actions}</div><div class="edms-docnav-label">${__("Document")}</div>${nav}</div></div>`);
		this.$main.find("[data-tab]").on("click", (e) => this.go("document", doc.name, $(e.currentTarget).attr("data-tab")));
		this.$main.find("[data-act]").on("click", (e) => { this.$main.find(".edms-dropdown").removeClass("open"); this.doc_action($(e.currentTarget).attr("data-act")); });
		const $t = this.$main.find(".edms-doc-tab");
		const fn = this["tab_" + tab] || this.tab_preview;
		fn.call(this, $t, doc, panel);
	}

	panel(html) {
		return `<div class="edms-panel">${html}</div>`;
	}

	empty(text) {
		return `<div class="edms-empty">${ei("inbox")}${text}</div>`;
	}

	tab_preview($t, doc) {
		if (!doc.latest_file) return $t.html(this.panel(this.empty(__("This document has no file yet."))));
		const url = `/api/method/edms.ui_api.file_inline?document_file=${encodeURIComponent(doc.latest_file)}`;
		const mt = doc.mimetype || "";
		let inner;
		if (mt === "application/pdf") inner = `<iframe src="${url}#view=FitH"></iframe>`;
		else if (["image/png", "image/jpeg", "image/gif", "image/webp", "image/bmp"].includes(mt)) inner = `<img src="${url}">`;
		else if (mt.startsWith("image/")) inner = `<img src="/api/method/edms.ui_api.thumbnail?document_file=${encodeURIComponent(doc.latest_file)}&width=1200">`;
		else {
			inner = `<div class="edms-muted" style="padding:10px">${__("Loading content…")}</div>`;
			this.call("edms.ui_api.get_document_content", { document: doc.name }).then((r) =>
				$t.find(".edms-preview").html(
					(r.content ? `<pre>${esc(r.content)}</pre>` : this.empty(__("No preview available for {0}", [esc(mt)]))) +
					`<div style="text-align:center;padding:10px"><a class="edms-btn edms-btn-primary" href="/api/method/edms.ui_api.file_download?document_file=${encodeURIComponent(doc.latest_file)}">${ei("download")} ${__("Download")} ${esc(doc.file_name)}</a></div>`
				)
			);
		}
		$t.html(`<div class="edms-preview">${inner}</div>`);
	}

	tab_properties($t, doc) {
		const p = (label, value, help) => `<div class="prop"><label>${label}:</label>${value || ""}${help ? `<div class="help">${help}</div>` : ""}</div>`;
		$t.html(this.panel(`<div class="edms-props">
			${p(__("Label"), esc(doc.label), __("The name of the document."))}
			${p(__("Document type"), `<a data-type="${esc(doc.document_type)}">${esc(doc.document_type)}</a>`, __("The document type of the document."))}
			${p(__("Description"), esc(doc.description), __("An optional short text describing a document."))}
			${p(__("Date created"), fmtdt(doc.creation), __("The date and time of the document creation."))}
			${p(__("Created by"), esc(doc.owner_name))}
			${p(__("UUID"), esc(doc.uuid), __("UUID of a document, universally Unique ID. An unique identifier generated for each document."))}
			${p(__("Language"), esc(doc.language))}
			${p(__("File"), esc(doc.file_name))} ${p(__("MIME type"), esc(doc.mimetype))}
			${p(__("Size"), fsize(doc.file_size))} ${p(__("Pages"), doc.page_count)}
			${p(__("Checksum"), `<code>${esc(doc.checksum)}</code>`)}
			${p(__("Status"), esc(doc.status))}
			${panel_btn(this.cur.panel.can_write, "edit", __("Edit properties"))}
		</div>`));
		$t.find("[data-type]").on("click", (e) => this.go("type", $(e.currentTarget).attr("data-type")));
		$t.find("[data-edit]").on("click", () => this.doc_action("edit"));
	}

	tab_metadata($t, doc, panel) {
		const rows = doc.metadata.map((m) => `<tr><td><b>${esc(m.label)}</b>${m.required ? ' <span style="color:var(--fi-danger)">*</span>' : ""}</td><td>${esc(m.value)}</td><td class="edms-muted">${esc(m.validation || "")}</td></tr>`).join("");
		$t.html(this.panel(
			(rows ? `<table class="edms-table"><thead><tr><th>${__("Type")}</th><th>${__("Value")}</th><th>${__("Validation")}</th></tr></thead><tbody>${rows}</tbody></table>` : this.empty(__("No metadata for this document type."))) +
			(panel.can_write ? `<div style="margin-top:16px"><button class="edms-btn edms-btn-primary" data-edit>${ei("edit")} ${__("Edit metadata")}</button></div>` : "")
		));
		$t.find("[data-edit]").on("click", () => this.edit_metadata());
	}

	edit_metadata() {
		const { doc } = this.cur;
		const fields = doc.metadata.map((m) => ({
			fieldname: m.metadata_type,
			label: m.label,
			fieldtype: m.options.length ? "Select" : m.validation === "Date" ? "Date" : "Data",
			options: m.options.length ? ["", ...m.options].join("\n") : undefined,
			reqd: m.required,
			default: m.value,
		}));
		if (!fields.length) return frappe.msgprint(__("The document type {0} has no metadata types.", [doc.document_type]));
		const d = new frappe.ui.Dialog({
			title: __("Edit metadata"),
			fields,
			primary_action_label: __("Save"),
			primary_action: (v) => {
				this.call("edms.ui_api.update_document", { document: doc.name, values: JSON.stringify({ metadata: v }) }, { freeze: true }).then(() => {
					d.hide();
					frappe.show_alert({ message: __("Metadata saved"), indicator: "green" });
					this.reload_doc("metadata");
				});
			},
		});
		d.$wrapper.addClass("edms-modal");
		d.show();
	}

	tab_files($t, doc, panel) {
		const rows = panel.files.map((f) => `<tr><td>${when(f.creation)}<div class="edms-muted" style="font-size:12px">${fmtdt(f.creation)}</div></td>
			<td><a href="/api/method/edms.ui_api.file_download?document_file=${encodeURIComponent(f.name)}">${esc(f.filename)}</a>${f.is_latest ? ` <span class="edms-badge edms-badge-orange">${__("Latest")}</span>` : ""}</td>
			<td>${esc(f.mimetype)}</td><td>${fsize(f.size)}</td><td>${f.page_count || ""}</td><td>${esc(f.action)}</td><td>${esc(f.comment || "")}</td>
			<td class="center" style="white-space:nowrap">
				<a class="edms-btn edms-btn-dark edms-btn-sm" href="/api/method/edms.ui_api.file_download?document_file=${encodeURIComponent(f.name)}">${ei("download")}</a>
				${panel.can_write && !f.is_latest ? `<button class="edms-btn edms-btn-dark edms-btn-sm" data-revert="${esc(f.name)}" title="${__("Make latest")}">${ei("restore")}</button>` : ""}
				${panel.can_write && panel.files.length > 1 ? `<button class="edms-btn edms-btn-danger edms-btn-sm" data-delfile="${esc(f.name)}">${ei("trash")}</button>` : ""}
			</td></tr>`).join("");
		$t.html(this.panel(
			(panel.can_write ? `<div style="margin-bottom:14px"><button class="edms-btn edms-btn-primary" data-upload>${ei("upload")} ${__("Upload new file")}</button></div>` : "") +
			(rows ? `<table class="edms-table"><thead><tr><th>${__("Date")}</th><th>${__("File")}</th><th>${__("MIME type")}</th><th>${__("Size")}</th><th>${__("Pages")}</th><th>${__("Action")}</th><th>${__("Comment")}</th><th class="center">${__("Actions")}</th></tr></thead><tbody>${rows}</tbody></table>` : this.empty(__("No files")))
		));
		$t.find("[data-upload]").on("click", () => this.doc_action("upload"));
		$t.find("[data-revert]").on("click", (e) => this.call("edms.api.revert_to_file", { document_file: $(e.currentTarget).attr("data-revert") }, { freeze: true }).then(() => this.reload_doc("files")));
		$t.find("[data-delfile]").on("click", (e) => frappe.confirm(__("Delete this file?"), () => this.call("edms.api.delete_document_file", { document_file: $(e.currentTarget).attr("data-delfile") }).then(() => this.reload_doc("files"))));
	}

	tab_versions($t, doc, panel) {
		const rows = panel.versions.map((v) => `<tr><td>#${v.version_number}</td><td>${fmtdt(v.creation)}</td><td>${v.page_count}</td><td>${esc(v.comment || "")}</td>
			<td>${v.active ? `<span class="edms-badge edms-badge-green">${__("Active")}</span>` : ""}</td>
			<td class="center" style="white-space:nowrap"><a class="edms-btn edms-btn-dark edms-btn-sm" href="/api/method/edms.api.download_version_pdf?version=${encodeURIComponent(v.name)}" title="${__("Export as PDF")}">${ei("download")} PDF</a>
			${panel.can_write && !v.active ? `<button class="edms-btn edms-btn-dark edms-btn-sm" data-activate="${esc(v.name)}">${__("Activate")}</button>` : ""}</td></tr>`).join("");
		$t.html(this.panel(rows ? `<table class="edms-table"><thead><tr><th>${__("Version")}</th><th>${__("Date")}</th><th>${__("Pages")}</th><th>${__("Comment")}</th><th>${__("Status")}</th><th class="center">${__("Actions")}</th></tr></thead><tbody>${rows}</tbody></table>` : this.empty(__("No versions"))));
		$t.find("[data-activate]").on("click", (e) => this.call("edms.api.activate_version", { version: $(e.currentTarget).attr("data-activate") }).then(() => this.reload_doc("versions")));
	}

	tab_cabinets($t, doc, panel) {
		const rows = doc.cabinets.map((c) => `<tr><td><a data-cab="${esc(c)}">${esc(c)}</a></td><td class="center">${panel.can_write ? `<button class="edms-btn edms-btn-danger edms-btn-sm" data-rm="${esc(c)}">${__("Remove")}</button>` : ""}</td></tr>`).join("");
		$t.html(this.panel(
			(panel.can_write ? `<div style="margin-bottom:14px"><button class="edms-btn edms-btn-primary" data-add>${ei("plus")} ${__("Add to cabinets")}</button></div>` : "") +
			(rows ? `<table class="edms-table"><thead><tr><th>${__("Cabinet")}</th><th class="center">${__("Actions")}</th></tr></thead><tbody>${rows}</tbody></table>` : this.empty(__("This document is not in any cabinet.")))
		));
		$t.find("[data-cab]").on("click", (e) => this.go("cabinet", $(e.currentTarget).attr("data-cab")));
		$t.find("[data-rm]").on("click", (e) => this.save_doc({ cabinets: doc.cabinets.filter((c) => c !== $(e.currentTarget).attr("data-rm")) }, "cabinets"));
		$t.find("[data-add]").on("click", () => this.pick("DMS Cabinet", __("Add to cabinet"), (v) => this.save_doc({ cabinets: [...new Set([...doc.cabinets, v])] }, "cabinets")));
	}

	tab_tags($t, doc, panel) {
		const chips = doc.tags.map((t) => `<span class="edms-chip" style="background:${esc(t.color)}">${esc(t.tag)}${panel.can_write ? ` <a data-rm="${esc(t.tag)}">&times;</a>` : ""}</span>`).join("");
		$t.html(this.panel((chips || this.empty(__("No tags attached."))) +
			(panel.can_write ? `<div style="margin-top:14px"><button class="edms-btn edms-btn-primary" data-add>${ei("tag")} ${__("Attach tag")}</button></div>` : "")));
		const tags = doc.tags.map((t) => t.tag);
		$t.find("[data-rm]").on("click", (e) => this.save_doc({ tags: tags.filter((t) => t !== $(e.currentTarget).attr("data-rm")) }, "tags"));
		$t.find("[data-add]").on("click", () => this.pick("DMS Tag", __("Attach tag"), (v) => this.save_doc({ tags: [...new Set([...tags, v])] }, "tags")));
	}

	tab_comments($t, doc) {
		$t.html(this.panel(`<div class="edms-form"><textarea class="form-control" rows="3" placeholder="${__("Write a comment…")}"></textarea>
			<div style="margin:10px 0 16px"><button class="edms-btn edms-btn-primary" data-add>${ei("comment")} ${__("Add comment")}</button></div></div><div class="edms-comments">${__("Loading…")}</div>`));
		const load = () => this.call("edms.ui_api.get_comments", { document: doc.name }).then((rows) =>
			$t.find(".edms-comments").html(rows.length ? rows.map((c) => `<div class="edms-comment"><b>${esc(frappe.user.full_name(c.owner))}</b> <span class="edms-muted">${when(c.creation)}</span><div style="margin-top:6px">${c.content}</div></div>`).join("") : this.empty(__("No comments yet.")))
		);
		load();
		$t.find("[data-add]").on("click", () => {
			const text = $t.find("textarea").val().trim();
			if (text) this.call("edms.ui_api.add_comment", { document: doc.name, text }).then(() => { $t.find("textarea").val(""); load(); });
		});
	}

	tab_checkout($t, doc, panel) {
		const c = panel.checkout;
		$t.html(this.panel(c
			? `<div class="edms-props"><div class="prop"><label>${__("Checked out by")}:</label>${esc(frappe.user.full_name(c.user))}</div>
				<div class="prop"><label>${__("Checked out on")}:</label>${fmtdt(c.checkout_on)}</div>
				<div class="prop"><label>${__("Expires")}:</label>${fmtdt(c.expiration)} (${when(c.expiration)})</div>
				<div class="prop"><label>${__("New files blocked")}:</label>${c.block_new_file ? __("Yes") : __("No")}</div></div>
				${panel.can_write ? `<button class="edms-btn edms-btn-primary" data-in>${ei("unlock")} ${__("Check in")}</button>` : ""}`
			: `<p>${__("This document is not checked out.")}</p>${panel.can_write ? `<button class="edms-btn edms-btn-primary" data-out>${ei("lock")} ${__("Check out")}</button>` : ""}`));
		$t.find("[data-in],[data-out]").on("click", () => this.doc_action("checkout"));
	}

	tab_duplicates($t, doc, panel) {
		const rows = panel.duplicates.map((d) => `<tr><td><a data-doc="${esc(d.name)}">${esc(d.label)}</a></td><td>${esc(d.document_type)}</td><td>${esc(d.status)}</td></tr>`).join("");
		$t.html(this.panel(rows ? `<table class="edms-table"><thead><tr><th>${__("Label")}</th><th>${__("Type")}</th><th>${__("Status")}</th></tr></thead><tbody>${rows}</tbody></table>` : this.empty(__("No duplicates found (based on file checksum)."))));
	}

	tab_indexes($t, doc, panel) {
		const rows = panel.index_entries.map((i) => `<tr><td><a data-node="${esc(i.name)}">${esc(i.full_path)}</a></td></tr>`).join("");
		$t.html(this.panel(rows ? `<table class="edms-table"><thead><tr><th>${__("Index node")}</th></tr></thead><tbody>${rows}</tbody></table>` : this.empty(__("This document is not in any index."))));
		$t.find("[data-node]").on("click", (e) => this.go("index", $(e.currentTarget).attr("data-node")));
	}

	tab_events($t, doc) {
		$t.html(this.panel(__("Loading…")));
		this.call("edms.ui_api.get_events", { document: doc.name }).then((rows) =>
			$t.html(this.panel(`<table class="edms-table"><thead><tr><th>${__("Date")}</th><th>${__("Actor")}</th><th>${__("Event")}</th><th>${__("Details")}</th></tr></thead><tbody>
				${rows.map((r) => `<tr><td style="white-space:nowrap">${fmtdt(r.timestamp)}</td><td>${esc(frappe.user.full_name(r.user))}</td><td>${esc(r.event)}</td><td>${esc(r.details)}</td></tr>`).join("")}</tbody></table>`))
		);
	}

	tab_content($t, doc, panel) {
		$t.html(this.panel(__("Loading…")));
		this.call("edms.ui_api.get_document_content", { document: doc.name }).then((r) => {
			$t.html(this.panel(`<div style="margin-bottom:12px"><b>${__("Status")}:</b> ${esc(r.ocr_status || "—")}
				${r.can_write ? `<button class="edms-btn edms-btn-primary edms-btn-sm" style="margin-left:12px" data-ocr>${ei("ocr")} ${__("Submit for OCR")}</button>
				<button class="edms-btn edms-btn-outline edms-btn-sm" data-edit>${ei("edit")} ${__("Edit")}</button>` : ""}</div>
				${r.content ? `<div class="edms-content-text">${esc(r.content)}</div>` : this.empty(__("No text content extracted."))}`));
			$t.find("[data-ocr]").on("click", () => this.doc_action("ocr"));
			$t.find("[data-edit]").on("click", () => {
				const d = new frappe.ui.Dialog({
					title: __("Edit content"), size: "extra-large",
					fields: [{ fieldname: "content", fieldtype: "Code", default: r.content }],
					primary_action_label: __("Save"),
					primary_action: (v) => this.call("edms.ui_api.save_document_content", { document: doc.name, content: v.content || "" }).then(() => { d.hide(); this.reload_doc("content"); }),
				});
				d.$wrapper.addClass("edms-modal");
				d.show();
			});
		});
	}

	tab_signatures($t, doc, panel) {
		const sigs = panel.signatures.map((s) => `<div class="edms-sig"><img src="${s.signature}"><div><b>${esc(s.text || s.internal_name || "")}</b></div><div class="edms-muted" style="font-size:12px">${esc(frappe.user.full_name(s.signed_by))} · ${fmtdt(s.signed_on)}</div></div>`).join("");
		$t.html(this.panel((sigs || this.empty(__("No signatures captured."))) + `<div style="margin-top:12px"><button class="edms-btn edms-btn-primary" data-sign>${ei("sign")} ${__("Capture signature")}</button></div>`));
		$t.find("[data-sign]").on("click", () => this.doc_action("signature"));
	}

	tab_smart_links($t, doc, panel) {
		const html = panel.smart_links.map((l) => `<div class="edms-subtitle" style="font-size:16px">${ei("link")} ${esc(l.label)} <span class="edms-muted">(${l.documents.length})</span></div>
			${l.error ? `<div style="color:var(--fi-danger)">${esc(l.error)}</div>` : ""}
			${l.documents.length ? this.table_simple(l.documents) : `<p class="edms-muted">${__("No related documents.")}</p>`}`).join("");
		$t.html(this.panel(html || this.empty(__("No smart links are configured for this document type."))));
	}

	table_simple(docs) {
		return `<table class="edms-table" style="margin-bottom:18px"><thead><tr><th>${__("Label")}</th><th>${__("Type")}</th><th>${__("Created")}</th></tr></thead><tbody>
			${docs.map((d) => `<tr><td><a data-doc="${esc(d.name)}">${esc(d.label)}</a></td><td>${esc(d.document_type)}</td><td>${when(d.creation)}</td></tr>`).join("")}</tbody></table>`;
	}

	tab_web_links($t, doc, panel) {
		const rows = panel.web_links.map((l) => `<tr><td>${esc(l.label)}</td><td>${l.url ? `<a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.url)} ${ei("external")}</a>` : `<span style="color:var(--fi-danger)">${esc(l.error)}</span>`}</td></tr>`).join("");
		$t.html(this.panel(rows ? `<table class="edms-table"><thead><tr><th>${__("Label")}</th><th>${__("URL")}</th></tr></thead><tbody>${rows}</tbody></table>` : this.empty(__("No web links are configured for this document type."))));
	}

	tab_workflows($t, doc, panel) {
		const wfs = panel.workflows.map((w) => `<div class="edms-wf">
			<div style="display:flex;align-items:center;gap:12px"><b style="font-size:16px">${esc(w.workflow_label)}</b>
				<span class="edms-state" style="background:${STATE_COLORS[w.state_color] || "#6B7280"}">${esc(w.current_state)}</span>
				<span class="edms-muted">${__("since")} ${when(w.state_entered_on)}</span></div>
			<div class="edms-progress"><div style="width:${w.completion || 0}%"></div></div><div class="edms-muted" style="font-size:13px">${w.completion || 0}% ${__("complete")}</div>
			<div style="margin:12px 0;display:flex;gap:8px;flex-wrap:wrap">${w.transitions.map((t, i) => `<button class="edms-btn edms-btn-primary edms-btn-sm" data-wf="${esc(w.name)}" data-t="${i}">${esc(t.transition)} &rarr; ${esc(t.destination_state)}</button>`).join("") || `<span class="edms-muted">${__("No transitions available to you.")}</span>`}</div>
			<table class="edms-table"><thead><tr><th>${__("Date")}</th><th>${__("User")}</th><th>${__("Transition")}</th><th>${__("From")}</th><th>${__("To")}</th><th>${__("Comment")}</th></tr></thead><tbody>
			${w.log.map((l) => `<tr><td style="white-space:nowrap">${fmtdt(l.timestamp)}</td><td>${esc(frappe.user.full_name(l.user))}</td><td>${esc(l.transition)}</td><td>${esc(l.origin_state)}</td><td>${esc(l.destination_state)}</td><td>${esc(l.comment || "")}</td></tr>`).join("")}</tbody></table>
		</div>`).join("");
		const launch = panel.can_write && panel.launchable_workflows.length
			? `<div style="margin-bottom:14px">${panel.launchable_workflows.map((l) => `<button class="edms-btn edms-btn-outline edms-btn-sm" data-launch="${esc(l.name)}">${ei("flow")} ${__("Launch")} ${esc(l.label)}</button> `).join("")}</div>` : "";
		$t.html(this.panel(launch + (wfs || this.empty(__("No workflows running for this document.")))));
		$t.find("[data-launch]").on("click", (e) => this.call("edms.api.launch_workflow", { document: doc.name, workflow_template: $(e.currentTarget).attr("data-launch") }, { freeze: true }).then(() => this.reload_doc("workflows")));
		$t.find("[data-wf]").on("click", (e) => {
			const w = panel.workflows.find((x) => x.name === $(e.currentTarget).attr("data-wf"));
			const t = w.transitions[parseInt($(e.currentTarget).attr("data-t"))];
			const d = new frappe.ui.Dialog({
				title: `${w.workflow_label}: ${t.transition}`,
				fields: [...t.fields.map((f) => ({ ...f })), { fieldname: "__comment", fieldtype: "Small Text", label: __("Comment") }],
				primary_action_label: __("Submit"),
				primary_action: (v) => {
					const comment = v.__comment;
					delete v.__comment;
					this.call("edms.api.workflow_transition", { instance: w.name, transition: t.transition, comment, data: JSON.stringify(v) }, { freeze: true }).then(() => { d.hide(); this.reload_doc("workflows"); });
				},
			});
			d.$wrapper.addClass("edms-modal");
			d.show();
		});
	}

	pick(doctype, title, cb) {
		const d = new frappe.ui.Dialog({
			title,
			fields: [{ fieldname: "value", fieldtype: "Link", options: doctype, reqd: 1, label: __(doctype.replace("DMS ", "")) }],
			primary_action_label: __("Add"),
			primary_action: (v) => { d.hide(); cb(v.value); },
		});
		d.$wrapper.addClass("edms-modal");
		d.show();
	}

	save_doc(values, tab) {
		return this.call("edms.ui_api.update_document", { document: this.cur.doc.name, values: JSON.stringify(values) }, { freeze: true }).then(() => this.reload_doc(tab));
	}

	doc_action(act) {
		const { doc, panel } = this.cur;
		const name = doc.name;
		const done = (tab) => () => this.reload_doc(tab);
		const modal = (d) => { d.$wrapper.addClass("edms-modal"); d.show(); return d; };
		switch (act) {
			case "download":
				if (!doc.latest_file) return frappe.msgprint(__("This document has no file."));
				return window.open(`/api/method/edms.ui_api.file_download?document_file=${encodeURIComponent(doc.latest_file)}`);
			case "favorite":
				return this.call("edms.api.toggle_favorite", { document: name }).then((on) => { frappe.show_alert({ message: on ? __("Added to favorites") : __("Removed from favorites"), indicator: "green" }); this.reload_doc(); });
			case "edit": {
				const d = modal(new frappe.ui.Dialog({
					title: __("Edit properties"),
					fields: [
						{ fieldname: "label", fieldtype: "Data", label: __("Label"), reqd: 1, default: doc.label },
						{ fieldname: "description", fieldtype: "Small Text", label: __("Description"), default: doc.description },
						{ fieldname: "language", fieldtype: "Data", label: __("Language"), default: doc.language },
					],
					primary_action_label: __("Save"),
					primary_action: (v) => this.save_doc(v, "properties").then(() => d.hide()),
				}));
				return;
			}
			case "type": {
				const d = modal(new frappe.ui.Dialog({
					title: __("Change document type"),
					fields: [{ fieldname: "document_type", fieldtype: "Link", options: "DMS Document Type", label: __("Document type"), reqd: 1, default: doc.document_type }],
					primary_action_label: __("Save"),
					primary_action: (v) => this.save_doc(v, "properties").then(() => d.hide()),
				}));
				return;
			}
			case "upload":
				return this.upload_new_file();
			case "checkout":
				if (doc.checked_out) return this.call("edms.api.checkin_document", { document: name }, { freeze: true }).then(done("checkout"));
				{
					const d = modal(new frappe.ui.Dialog({
						title: __("Check out document"),
						fields: [
							{ fieldname: "hours", fieldtype: "Int", label: __("Check out period (hours)"), default: panel.default_checkout_hours, reqd: 1 },
							{ fieldname: "block_new_file", fieldtype: "Check", label: __("Block new file uploads by other users"), default: 1 },
						],
						primary_action_label: __("Check out"),
						primary_action: (v) => this.call("edms.api.checkout_document", { document: name, ...v }, { freeze: true }).then(() => { d.hide(); this.reload_doc("checkout"); }),
					}));
				}
				return;
			case "ocr":
				return this.call("edms.api.run_text_extraction", { document: name }).then(() => frappe.show_alert({ message: __("Document queued for OCR / parsing"), indicator: "green" }));
			case "signature": {
				const d = modal(new frappe.ui.Dialog({
					title: __("Capture signature"),
					fields: [
						{ fieldname: "signature", fieldtype: "Signature", label: __("Signature"), reqd: 1 },
						{ fieldname: "text", fieldtype: "Data", label: __("Text (name / designation)") },
						{ fieldname: "internal_name", fieldtype: "Data", label: __("Internal name") },
					],
					primary_action_label: __("Save"),
					primary_action: (v) => this.call("edms.api.capture_signature", { document: name, ...v }, { freeze: true }).then(() => { d.hide(); this.reload_doc("signatures"); }),
				}));
				return;
			}
			case "email":
				return new frappe.views.CommunicationComposer({ doc: { doctype: "DMS Document", name }, frm: null, subject: doc.label, attachments: [] });
			case "desk":
				return frappe.set_route("Form", "DMS Document", name);
			case "trash":
				return frappe.confirm(__("Move this document to the trash can?"), () => this.call("edms.api.trash_documents", { documents: JSON.stringify([name]) }).then(done()));
			case "restore":
				return this.call("edms.api.restore_documents", { documents: JSON.stringify([name]) }).then(done());
			case "delete":
				return frappe.confirm(__("Permanently delete this document and all its files?"), () => this.call("edms.api.delete_documents", { documents: JSON.stringify([name]) }).then(() => this.go("documents", "trash")));
		}
	}

	upload_new_file() {
		const { doc } = this.cur;
		const d = new frappe.ui.Dialog({
			title: __("Upload new file"),
			fields: [
				{ fieldname: "zone", fieldtype: "HTML" },
				{ fieldname: "action", fieldtype: "Select", label: __("Action"), default: "Replace", options: [
					{ value: "Replace", label: __("Replace. Create a new version and use the new file pages.") },
					{ value: "Append", label: __("Append. Create a new version and append the new file pages.") },
					{ value: "Keep", label: __("Keep. Do not create a new version and keep the current version pages.") },
				] },
				{ fieldname: "comment", fieldtype: "Small Text", label: __("Comment") },
			],
			primary_action_label: __("Upload"),
			primary_action: (v) => {
				if (!files.length) return frappe.msgprint(__("Please select a file"));
				const fd = new FormData();
				fd.append("file", files[0], files[0].name);
				fd.append("document", doc.name);
				fd.append("action", v.action);
				fd.append("comment", v.comment || "");
				this.xhr("edms.api.upload_document_file", fd, d).then(() => { d.hide(); this.reload_doc("files"); });
			},
		});
		let files = [];
		this.dropzone(d.fields_dict.zone.$wrapper, false, (f) => (files = f));
		d.$wrapper.addClass("edms-modal");
		d.show();
	}

	dropzone($wrap, multiple, on_change) {
		$wrap.html(`<div class="edms-dropzone">${ei("upload")}<b>${__("Drop files here or click to browse")}</b>
			<input type="file" ${multiple ? "multiple" : ""} style="display:none"></div><div class="edms-filelist"></div>`);
		let files = [];
		const $z = $wrap.find(".edms-dropzone");
		const $in = $wrap.find("input");
		const show = () => {
			$wrap.find(".edms-filelist").html(files.map((f, i) => `<div><span>${esc(f.name)}</span><span>${fsize(f.size)} <a data-rm="${i}">&times;</a></span></div>`).join(""));
			$wrap.find("[data-rm]").on("click", (e) => { files.splice(parseInt($(e.currentTarget).attr("data-rm")), 1); show(); on_change(files); });
		};
		const add = (list) => { files = multiple ? files.concat([...list]) : [...list].slice(0, 1); show(); on_change(files); };
		$z.on("click", () => $in[0].click());
		$in.on("change", (e) => add(e.target.files));
		$z.on("dragover", (e) => { e.preventDefault(); $z.addClass("drag"); });
		$z.on("dragleave", () => $z.removeClass("drag"));
		$z.on("drop", (e) => { e.preventDefault(); $z.removeClass("drag"); add(e.originalEvent.dataTransfer.files); });
	}

	xhr(method, fd, dialog) {
		return new Promise((resolve, reject) => {
			const xhr = new XMLHttpRequest();
			xhr.open("POST", `/api/method/${method}`);
			xhr.setRequestHeader("X-Frappe-CSRF-Token", frappe.csrf_token);
			xhr.setRequestHeader("Accept", "application/json");
			frappe.show_progress(__("Uploading"), 0, 100);
			xhr.upload.onprogress = (e) => e.lengthComputable && frappe.show_progress(__("Uploading"), e.loaded, e.total);
			xhr.onload = () => {
				frappe.hide_progress();
				let r = {};
				try { r = JSON.parse(xhr.responseText); } catch (e) { /* */ }
				if (xhr.status === 200) return resolve(r.message);
				let msg = __("Upload failed");
				try { msg = JSON.parse(JSON.parse(r._server_messages)[0]).message; } catch (e) { /* */ }
				frappe.msgprint({ title: __("Error"), message: msg, indicator: "red" });
				reject(msg);
			};
			xhr.onerror = () => { frappe.hide_progress(); reject(); };
			xhr.send(fd);
		});
	}

	// ------------------------------------------------------------ new document wizard
	render_upload() {
		const s = { step: 1, files: [], cabinets: new Set(), tags: new Set(), setup: null };
		const steps = [__("Document type"), __("Metadata"), __("Cabinets & tags"), __("Upload")];
		this.$main.html(this.title("upload", __("New document")) + `<div class="edms-panel edms-form"><div class="edms-steps"></div><div class="edms-step"></div>
			<div style="margin-top:20px;display:flex;gap:10px"><button class="edms-btn edms-btn-outline" data-back>${__("Previous")}</button>
			<button class="edms-btn edms-btn-primary" data-next>${__("Next")}</button></div></div>`);
		const $step = this.$main.find(".edms-step");
		let fg1, fg2;
		const draw = () => {
			this.$main.find(".edms-steps").html(steps.map((t, i) => `<span class="${i + 1 === s.step ? "on" : ""}">${i + 1}. ${t}</span>`).join(""));
			this.$main.find("[data-back]").toggle(s.step > 1);
			this.$main.find("[data-next]").html(s.step === 4 ? `${ei("upload")} ${__("Upload")}` : __("Next"));
			$step.empty();
			if (s.step === 1) {
				fg1 = new frappe.ui.FieldGroup({
					body: $step,
					fields: [
						{ fieldname: "document_type", fieldtype: "Select", label: __("Document type"), reqd: 1, options: this.boot.document_types.join("\n"), default: s.document_type || (s.setup && s.setup.document_type) || this.boot.document_types[0] },
						{ fieldname: "label", fieldtype: "Autocomplete", label: __("Label"), description: __("Leave empty to use the file name"), default: s.label },
						{ fieldtype: "Column Break" },
						{ fieldname: "description", fieldtype: "Small Text", label: __("Description"), default: s.description },
						{ fieldname: "language", fieldtype: "Data", label: __("Language"), default: s.language || "eng" },
					],
				});
				fg1.make();
				const load_labels = (dt) => this.call("edms.api.get_upload_setup", { document_type: dt }).then((r) => { s.setup = r; fg1.fields_dict.label.set_data(r.quick_labels || []); });
				fg1.fields_dict.document_type.$input.on("change", () => load_labels(fg1.get_value("document_type")));
				load_labels(fg1.get_value("document_type"));
			} else if (s.step === 2) {
				const meta = (s.setup && s.setup.metadata) || [];
				if (!meta.length) return $step.html(`<p class="edms-muted">${__("This document type has no metadata. Click Next.")}</p>`);
				fg2 = new frappe.ui.FieldGroup({
					body: $step,
					fields: meta.map((m) => ({
						fieldname: m.metadata_type, label: m.label, reqd: m.required, description: m.help,
						fieldtype: m.options.length ? "Select" : m.validation === "Date" ? "Date" : "Data",
						options: m.options.length ? ["", ...m.options].join("\n") : undefined,
						default: (s.metadata && s.metadata[m.metadata_type]) || m.default,
					})),
				});
				fg2.make();
			} else if (s.step === 3) {
				$step.html(`<div class="row"><div class="col-md-6"><label class="control-label"><b>${__("Cabinets")}</b></label><div class="edms-tree edms-cabs">${__("Loading…")}</div></div>
					<div class="col-md-6"><label class="control-label"><b>${__("Tags")}</b></label><div class="edms-tagpick">${this.boot.tags.map((t) => `<span class="edms-chip" data-tag="${esc(t.name)}" style="cursor:pointer;background:${s.tags.has(t.name) ? esc(t.color || "#F16021") : "#9CA3AF"}" data-color="${esc(t.color || "#F16021")}">${esc(t.name)}</span>`).join("") || `<span class="edms-muted">${__("No tags defined.")}</span>`}</div></div></div>`);
				this.call("edms.ui_api.get_cabinet_tree").then((rows) => {
					const depth = {};
					$step.find(".edms-cabs").html(rows.map((r) => {
						depth[r.name] = r.parent_dms_cabinet ? (depth[r.parent_dms_cabinet] || 0) + 1 : 0;
						return `<label style="display:block;padding:4px 0 4px ${depth[r.name] * 22}px;font-weight:500"><input type="checkbox" value="${esc(r.name)}" ${s.cabinets.has(r.name) ? "checked" : ""} style="accent-color:var(--fi-orange)"> ${esc(r.cabinet_name)}</label>`;
					}).join("") || `<span class="edms-muted">${__("No cabinets defined.")}</span>`);
					$step.find(".edms-cabs input").on("change", (e) => (e.target.checked ? s.cabinets.add(e.target.value) : s.cabinets.delete(e.target.value)));
				});
				$step.find("[data-tag]").on("click", (e) => {
					const $c = $(e.currentTarget), t = $c.attr("data-tag");
					s.tags.has(t) ? s.tags.delete(t) : s.tags.add(t);
					$c.css("background", s.tags.has(t) ? $c.attr("data-color") : "#9CA3AF");
				});
			} else {
				$step.html(`<div class="edms-up"></div><label style="margin-top:12px;display:block"><input type="checkbox" class="edms-uncompress" style="accent-color:var(--fi-orange)" ${s.setup && s.setup.uncompress === "Always" ? "checked" : ""}> ${__("Uncompress .zip files (create one document per file inside)")}</label>`);
				this.dropzone($step.find(".edms-up"), true, (f) => (s.files = f));
			}
		};
		const collect = () => {
			if (s.step === 1) {
				const v = fg1.get_values();
				if (!v) return false;
				Object.assign(s, v);
			} else if (s.step === 2 && fg2 && (s.setup.metadata || []).length) {
				const v = fg2.get_values();
				if (!v) return false;
				s.metadata = v;
			}
			return true;
		};
		this.$main.find("[data-back]").on("click", () => { collect(); s.step--; draw(); });
		this.$main.find("[data-next]").on("click", () => {
			if (!collect()) return;
			if (s.step < 4) { s.step++; fg2 = s.step === 2 ? null : fg2; return draw(); }
			if (!s.files.length) return frappe.msgprint(__("Please select at least one file"));
			const fd = new FormData();
			s.files.forEach((f) => fd.append("files", f, f.name));
			fd.append("document_type", s.document_type);
			fd.append("label", s.label || "");
			fd.append("description", s.description || "");
			fd.append("language", s.language || "eng");
			fd.append("metadata", JSON.stringify(s.metadata || {}));
			fd.append("cabinets", JSON.stringify([...s.cabinets]));
			fd.append("tags", JSON.stringify([...s.tags]));
			fd.append("uncompress", this.$main.find(".edms-uncompress").is(":checked") ? 1 : 0);
			this.xhr("edms.api.upload_documents", fd).then((docs) => {
				frappe.show_alert({ message: __("{0} document(s) created", [docs.length]), indicator: "green" });
				docs.length === 1 ? this.go("document", docs[0].name) : this.go("documents", "recent");
			});
		});
		draw();
	}

	// ------------------------------------------------------------ cabinets
	render_cabinets() {
		this.call("edms.ui_api.get_cabinets").then((r) => this.cabinet_page(null, r));
	}

	render_cabinet(name) {
		this.call("edms.ui_api.get_cabinets", { parent: name }).then((r) => this.cabinet_page(name, r));
	}

	cabinet_page(name, r) {
		const crumbs = r.path.length ? `<div class="edms-crumbs"><a data-root>${__("Cabinets")}</a>${r.path.map((p, i) => i < r.path.length - 1 ? `<a data-cab="${esc(p.name)}">${esc(p.cabinet_name)}</a>` : `<b>${esc(p.cabinet_name)}</b>`).join("")}</div>` : "";
		const rows = r.cabinets.map((c) => `<tr><td><a data-cab="${esc(c.name)}">${esc(c.cabinet_name)}</a></td><td>${c.document_count}</td><td>${c.children}</td>
			<td class="center"><button class="edms-btn edms-btn-dark edms-btn-sm" data-cab="${esc(c.name)}">${ei("eye")}</button></td>
			<td class="center"><div class="edms-dropdown"><button class="edms-btn edms-btn-dark edms-btn-sm" data-action="dd">${ei("dots")}</button><div class="edms-dropdown-menu">
				<a data-child="${esc(c.name)}">${ei("plus")} ${__("Add child")}</a><a data-deskcab="${esc(c.name)}">${ei("edit")} ${__("Edit")}</a>
				<a data-delcab="${esc(c.name)}">${ei("trash")} ${__("Delete")}</a></div></div></td></tr>`).join("");
		const title = name ? r.path[r.path.length - 1].cabinet_name : __("Cabinets");
		this.$main.html(this.title("cabinet", esc(title), r.can_create ? `<button class="edms-btn edms-btn-primary" data-new>${ei("plus")} ${name ? __("Add child") : __("Create cabinet")}</button>` : "") + crumbs +
			(rows || !name ? `<div class="edms-subtitle">${name ? __("Sub-cabinets") : __("Total: {0}", [r.cabinets.length])}</div>
			<div class="edms-panel" style="margin-bottom:18px">${rows ? `<table class="edms-table"><thead><tr><th>${__("Label")}</th><th>${__("Documents")}</th><th>${__("Sub-cabinets")}</th><th class="center">${__("Views")}</th><th class="center">${__("Actions")}</th></tr></thead><tbody>${rows}</tbody></table>` : this.empty(__("No cabinets yet."))}</div>` : "") +
			(name ? `<div class="edms-cab-docs"></div>` : ""));
		const $m = this.$main;
		$m.find("[data-cab]").on("click", (e) => this.go("cabinet", $(e.currentTarget).attr("data-cab")));
		$m.find("[data-root]").on("click", () => this.go("cabinets"));
		$m.find("[data-new]").on("click", () => this.new_cabinet(name));
		$m.find("[data-child]").on("click", (e) => this.new_cabinet($(e.currentTarget).attr("data-child")));
		$m.find("[data-deskcab]").on("click", (e) => frappe.set_route("Form", "DMS Cabinet", $(e.currentTarget).attr("data-deskcab")));
		$m.find("[data-delcab]").on("click", (e) => frappe.confirm(__("Delete this cabinet? Documents are not deleted."), () => this.call("edms.ui_api.delete_cabinet", { cabinet: $(e.currentTarget).attr("data-delcab") }).then(() => this.route())));
		if (name) {
			this.call("edms.ui_api.list_documents", { cabinet: name, page_length: 200 }).then((d) =>
				$m.find(".edms-cab-docs").html(`<div class="edms-subtitle">${__("Documents ({0})", [d.total])}</div><div class="edms-panel">${d.documents.length ? this.grid_html(d.documents) : this.empty(__("This cabinet has no documents."))}</div>`)
					.find("[data-open]").on("click", (e) => this.go("document", $(e.currentTarget).attr("data-open")))
			);
		}
	}

	new_cabinet(parent) {
		const d = new frappe.ui.Dialog({
			title: parent ? __("Add child cabinet to {0}", [parent]) : __("Create cabinet"),
			fields: [{ fieldname: "label", fieldtype: "Data", label: __("Label"), reqd: 1 }],
			primary_action_label: __("Save"),
			primary_action: (v) => this.call("edms.ui_api.create_cabinet", { label: v.label, parent }).then((n) => { d.hide(); this.go("cabinet", n); }),
		});
		d.$wrapper.addClass("edms-modal");
		d.show();
	}

	// ------------------------------------------------------------ tags / types / checkouts / indexes
	render_tags() {
		this.call("edms.ui_api.get_tags").then((r) => {
			const rows = r.tags.map((t) => `<tr><td><span class="edms-chip" style="background:${esc(t.color || "#F16021")}">${esc(t.name)}</span></td><td>${esc(t.description || "")}</td><td>${t.document_count}</td>
				<td class="center"><button class="edms-btn edms-btn-dark edms-btn-sm" data-tag="${esc(t.name)}">${ei("eye")}</button>
				<button class="edms-btn edms-btn-dark edms-btn-sm" data-edit="${esc(t.name)}">${ei("edit")}</button></td></tr>`).join("");
			this.$main.html(this.title("tag", __("Tags"), r.can_create ? `<button class="edms-btn edms-btn-primary" data-new>${ei("plus")} ${__("Create new tag")}</button>` : "") +
				`<div class="edms-subtitle">${__("Total: {0}", [r.tags.length])}</div><div class="edms-panel">${rows ? `<table class="edms-table"><thead><tr><th>${__("Label")}</th><th>${__("Description")}</th><th>${__("Documents")}</th><th class="center">${__("Actions")}</th></tr></thead><tbody>${rows}</tbody></table>` : this.empty(__("No tags yet."))}</div>`);
			this.$main.find("[data-tag]").on("click", (e) => this.go("tag", $(e.currentTarget).attr("data-tag")));
			this.$main.find("[data-edit]").on("click", (e) => frappe.set_route("Form", "DMS Tag", $(e.currentTarget).attr("data-edit")));
			this.$main.find("[data-new]").on("click", () => this.new_tag());
		});
	}

	new_tag() {
		const d = new frappe.ui.Dialog({
			title: __("Create new tag"),
			fields: [{ fieldname: "label", fieldtype: "Data", label: __("Label"), reqd: 1 }, { fieldname: "color", fieldtype: "Color", label: __("Color"), default: "#F16021" }],
			primary_action_label: __("Save"),
			primary_action: (v) => this.call("edms.ui_api.create_tag", v).then(() => {
				d.hide();
				this.call("edms.ui_api.get_boot").then((b) => (this.boot.tags = b.tags));
				this.go("tags");
				this.render_tags();
			}),
		});
		d.$wrapper.addClass("edms-modal");
		d.show();
	}

	render_types() {
		this.call("edms.ui_api.get_document_types").then((rows) => {
			this.$main.html(this.title("files", __("Document types")) + `<div class="edms-panel"><table class="edms-table"><thead><tr><th>${__("Label")}</th><th>${__("Documents")}</th><th>${__("Enabled")}</th><th class="center">${__("Views")}</th></tr></thead><tbody>
				${rows.map((r) => `<tr><td><a data-type="${esc(r.name)}">${esc(r.label)}</a></td><td>${r.document_count}</td><td>${r.enabled ? __("Yes") : __("No")}</td><td class="center"><button class="edms-btn edms-btn-dark edms-btn-sm" data-type="${esc(r.name)}">${ei("eye")}</button></td></tr>`).join("")}</tbody></table></div>`);
			this.$main.find("[data-type]").on("click", (e) => this.go("type", $(e.currentTarget).attr("data-type")));
		});
	}

	render_checkouts() {
		this.call("edms.ui_api.get_checkouts").then((rows) => {
			this.$main.html(this.title("userlock", __("Checkouts")) + `<div class="edms-subtitle">${__("Total: {0}", [rows.length])}</div><div class="edms-panel">${rows.length ? `<table class="edms-table"><thead><tr><th>${__("Document")}</th><th>${__("User")}</th><th>${__("Checked out")}</th><th>${__("Expires")}</th><th>${__("New files blocked")}</th></tr></thead><tbody>
				${rows.map((r) => `<tr><td><a data-doc="${esc(r.document)}">${esc(r.document)}</a></td><td>${esc(frappe.user.full_name(r.user))}</td><td>${fmtdt(r.checkout_on)}</td><td>${fmtdt(r.expiration)}</td><td>${r.block_new_file ? __("Yes") : __("No")}</td></tr>`).join("")}</tbody></table>` : this.empty(__("No documents are checked out."))}</div>`);
		});
	}

	render_index(node) {
		this.call("edms.api.get_index_browser", { node }).then((r) => {
			const crumbs = r.path.length ? `<div class="edms-crumbs"><a data-root>${__("Indexes")}</a>${r.path.map((p, i) => i < r.path.length - 1 ? `<a data-node="${esc(p.name)}">${esc(p.node_value)}</a>` : `<b>${esc(p.node_value)}</b>`).join("")}</div>` : "";
			const rows = r.children.map((c) => `<tr><td><a data-node="${esc(c.name)}">${esc(c.node_value)}</a></td><td>${c.total != null ? c.total : c.document_count || 0}</td><td class="center"><button class="edms-btn edms-btn-dark edms-btn-sm" data-node="${esc(c.name)}">${ei("eye")}</button></td></tr>`).join("");
			this.$main.html(this.title("list", node ? esc(r.path[r.path.length - 1].node_value) : __("Indexes")) + crumbs +
				(rows ? `<div class="edms-panel" style="margin-bottom:18px"><table class="edms-table"><thead><tr><th>${__("Value")}</th><th>${__("Documents")}</th><th class="center">${__("Views")}</th></tr></thead><tbody>${rows}</tbody></table></div>` : node ? "" : this.panel(this.empty(__("No index has entries yet. Configure index templates in Setup and rebuild.")))) +
				(r.documents.length ? `<div class="edms-subtitle">${__("Documents ({0})", [r.documents.length])}</div><div class="edms-panel">${this.table_simple(r.documents)}</div>` : ""));
			this.$main.find("[data-node]").on("click", (e) => this.go("index", $(e.currentTarget).attr("data-node")));
			this.$main.find("[data-root]").on("click", () => this.go("indexes"));
		});
	}
}

function panel_btn(show, attr, label) {
	return show ? `<button class="edms-btn edms-btn-primary" data-${attr}>${ei("edit")} ${label}</button>` : "";
}
