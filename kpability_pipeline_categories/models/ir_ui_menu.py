from copy import deepcopy

from odoo import api, models
from odoo.http import request


class IrUiMenu(models.Model):
    _inherit = "ir.ui.menu"

    @api.model
    def load_menus(self, debug):
        # Native menu caching does not include selected companies or membership.
        # Filter a COPY after that cache, on every request. Never mutate its value
        # or cache one salesperson's/company's category selection for another.
        menus = deepcopy(super().load_menus(debug))
        Category = self.env["crm.pipeline.category"]
        if request and "allowed_company_ids" not in self.env.context:
            # The native HTTP menu endpoint has no RPC context. Match the web
            # client's selected-company cookie, never trusting it as permission.
            try:
                selected = [int(cid) for cid in request.cookies.get("cids", "").split("-") if cid]
            except ValueError:
                selected = []
            authorized = set(self.env.user.company_ids.ids)
            selected = [cid for cid in selected if cid in authorized]
            Category = Category.with_context(
                allowed_company_ids=selected or self.env.user.company_id.ids,
            )
        all_category_menu_ids = set(
            Category.sudo().with_context(active_test=False).search([]).menu_id.ids
        )
        enabled = Category._pipeline_navigation_enabled()
        allowed_menu_ids = (
            set(Category._pipeline_navigation_categories().sudo().menu_id.ids)
            if enabled else set()
        )
        hidden = all_category_menu_ids - allowed_menu_ids
        if not enabled:
            for xmlid in Category._pipeline_navigation_menu_xmlids():
                menu = self.env.ref(xmlid, raise_if_not_found=False)
                if menu:
                    hidden.add(menu.id)
        for menu_id in hidden:
            menus.pop(menu_id, None)
        for menu in menus.values():
            menu["children"] = [child for child in menu["children"] if child in menus]

        # Entering CRM must not select a category, even with negative sequences.
        sales = self.env.ref("crm.crm_menu_sales")
        opportunities = self.env.ref("crm.menu_crm_opportunities")
        if sales.id in menus and opportunities.id in menus[sales.id]["children"]:
            children = menus[sales.id]["children"]
            children.remove(opportunities.id)
            children.insert(0, opportunities.id)
        return menus
