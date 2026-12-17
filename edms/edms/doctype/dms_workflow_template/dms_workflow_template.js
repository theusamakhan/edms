frappe.ui.form.on("DMS Workflow Template", {
	refresh(frm) {
		const colors = { Gray: "#6B7280", Blue: "#3B82F6", Green: "#10B981", Orange: "#F16021", Red: "#EF4444", Purple: "#8B5CF6", Yellow: "#F59E0B", Cyan: "#06B6D4", Pink: "#EC4899" };
		const e = frappe.utils.escape_html;
		const states = (frm.doc.states || []).map((s) => `<div style="border:2px solid ${colors[s.color] || "#6B7280"};border-radius:10px;padding:10px 14px;margin:6px;display:inline-block;min-width:140px">
			<b>${e(s.state_name)}</b>${s.initial ? ' <span class="indicator-pill orange">initial</span>' : ""}<div class="text-muted small">${s.completion || 0}%</div>
			${(frm.doc.transitions || []).filter((t) => t.origin_state === s.state_name).map((t) => `<div class="small">&rarr; ${e(t.transition_label)}: <b>${e(t.destination_state)}</b></div>`).join("")}</div>`).join("");
		frm.get_field("diagram_html").$wrapper.html(states || `<p class="text-muted">${__("Add states and transitions")}</p>`);
	},
});
