from frappe.utils.nestedset import NestedSet


class DMSIndexNode(NestedSet):
	nsm_parent_field = "parent_dms_index_node"

	def on_update(self):
		# tree maintenance only; skip ledger validation
		from frappe.utils.nestedset import update_nsm

		update_nsm(self)
