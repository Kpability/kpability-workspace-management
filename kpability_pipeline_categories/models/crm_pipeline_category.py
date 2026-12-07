import unicodedata
from ast import literal_eval

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.fields import Domain

from .res_config_settings import PIPELINE_NAVIGATION_PARAMETER


class CrmPipelineCategory(models.Model):
    _name = "crm.pipeline.category"
    _description = "CRM Pipeline Category"
    _rec_name = "s_name"
    _order = "n_sequence, s_name, id"

    s_name = fields.Char(string="Name", required=True, translate=True)
    s_description = fields.Text(string="Description", translate=True)
    n_sequence = fields.Integer(string="Sequence", default=10)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        index=True,
        help="Leave empty to share this category across companies. This does not grant access to opportunities.",
    )
    stage_ids = fields.Many2many(
        "crm.stage",
        "crm_pipeline_category_stage_rel",
        "category_id",
        "stage_id",
        string="Stages",
        help="Only these stages can be used by categorized records. Native sales-team restrictions still apply.",
    )
    s_normalized_name = fields.Char(compute="_compute_normalized_name", store=True, precompute=True)
    lead_count = fields.Integer(compute="_compute_lead_count")
    menu_id = fields.Many2one(
        "ir.ui.menu", string="Generated Sales Menu", copy=False, readonly=True,
        groups="base.group_system",
    )
    menu_action_id = fields.Many2one(
        "ir.actions.server", string="Generated Pipeline Action", copy=False, readonly=True,
        groups="base.group_system",
    )

    _name_scope_unique = models.Constraint(
        "UNIQUE NULLS NOT DISTINCT (company_id, s_normalized_name)",
        "A pipeline category with this name already exists in this company or shared scope, including archived categories.",
    )

    @api.depends("s_name")
    def _compute_normalized_name(self):
        for category in self.with_context(lang=None):
            name = unicodedata.normalize("NFKC", category.s_name or "")
            category.s_normalized_name = " ".join(name.split()).casefold()

    @api.constrains("s_name")
    def _check_name(self):
        for category in self:
            if not (category.s_name or "").strip():
                raise ValidationError(_("Enter a non-empty pipeline category name."))

    @api.depends("stage_ids")
    def _compute_lead_count(self):
        counts = dict(self.env["crm.lead"]._read_group(
            [("pipeline_category_id", "in", self.ids), ("type", "=", "opportunity")],
            ["pipeline_category_id"],
            ["__count"],
        ))
        for category in self:
            category.lead_count = counts.get(category, 0)

    def _check_assignable(self):
        """Shared assignment contract for CRM and optional category consumers."""
        self.check_access("read")
        if any(not category.active for category in self):
            raise ValidationError(_("Archived pipeline categories cannot be assigned. Choose an active category."))

    @api.constrains("stage_ids", "company_id")
    def _check_pipeline_usage(self):
        # Existence-only elevation is necessary for shared configuration: a
        # manager must not invalidate records hidden by ownership/company rules.
        # Never return their names, IDs, counts or other business data.
        leads = self.env["crm.lead"].sudo().with_context(active_test=False)
        for category in self:
            invalid = Domain("stage_id", "not in", category.stage_ids.ids)
            if category.company_id:
                invalid |= Domain("company_id", "!=", category.company_id.id)
            if leads.search_count(
                Domain("pipeline_category_id", "=", category.id) & invalid,
                limit=1,
            ):
                raise ValidationError(_(
                    "This change would invalidate existing leads or opportunities, including archived records. "
                    "Keep their stage mappings and company scope, or explicitly reclassify the records first."
                ))

    @api.ondelete(at_uninstall=False)
    def _unlink_except_used(self):
        if self.env["crm.lead"].sudo().with_context(active_test=False).search_count(
            [("pipeline_category_id", "in", self.ids)], limit=1,
        ):
            raise UserError(_("This pipeline category is used by CRM records. Archive it instead of deleting it."))

    @api.model
    def _pipeline_navigation_enabled(self):
        return self.env["ir.config_parameter"].sudo().get_bool(PIPELINE_NAVIGATION_PARAMETER)

    @api.model
    def _pipeline_navigation_menu_xmlids(self):
        return [
            "kpability_pipeline_categories.crm_pipeline_category_menu_config",
            "kpability_pipeline_categories.crm_pipeline_category_menu_overview",
            "kpability_pipeline_categories.crm_pipeline_category_menu_uncategorized",
        ]

    @api.model
    def _pipeline_navigation_domain(self):
        """Optional consumers may narrow navigation, never record permissions."""
        return Domain("active", "=", True) & Domain("company_id", "in", [False, *self.env.companies.ids])

    @api.model
    def _pipeline_navigation_categories(self):
        if not self.has_access("read"):
            return self.browse()
        return self.with_context(active_test=True).search(self._pipeline_navigation_domain())

    def _sync_pipeline_navigation(self):
        """Own only these generated menus/actions; callable only inside the ORM."""
        self.check_access("read")
        group = self.env.ref("sales_team.group_sale_salesman")
        parent = self.env.ref("crm.crm_menu_sales")
        model_id = self.env["ir.model"]._get_id(self._name)
        for category in self:
            # Managers may configure categories, not arbitrary menus or Python.
            # Elevation is limited to fixed metadata, with integer IDs in code.
            owner = category.sudo()
            action_values = {
                "name": category.s_name,
                "model_id": model_id,
                "state": "code",
                "group_ids": [(6, 0, group.ids)],
                "code": f"action = env['crm.pipeline.category'].browse({category.id}).action_open_menu_pipeline()",
            }
            if owner.menu_action_id:
                owner.menu_action_id.write(action_values)
            else:
                owner.menu_action_id = self.env["ir.actions.server"].sudo().create(action_values)
            menu_values = {
                "name": category.s_name,
                "parent_id": parent.id,
                "sequence": 10 + category.n_sequence,
                "active": category.active,
                "group_ids": [(6, 0, group.ids)],
                "action": f"ir.actions.server,{owner.menu_action_id.id}",
            }
            if owner.menu_id:
                owner.menu_id.write(menu_values)
            else:
                owner.menu_id = self.env["ir.ui.menu"].sudo().create(menu_values)

    @api.model_create_multi
    def create(self, vals_list):
        categories = super().create(vals_list)
        categories._sync_pipeline_navigation()
        return categories

    def write(self, vals):
        result = super().write(vals)
        if {"s_name", "n_sequence", "active"} & vals.keys():
            self._sync_pipeline_navigation()
        return result

    def unlink(self):
        menus = self.sudo().menu_id
        actions = self.sudo().menu_action_id
        result = super().unlink()
        menus.unlink()
        actions.unlink()
        return result

    def action_open_menu_pipeline(self):
        """Recheck stale/deep menu links with the caller's actual environment."""
        self.ensure_one()
        self.check_access("read")
        if not self._pipeline_navigation_enabled():
            raise UserError(_("Pipeline Categories is turned off. Ask an administrator to enable it in CRM Settings."))
        if self not in self._pipeline_navigation_categories():
            raise UserError(_("This category is no longer available in your Sales menu. Reload CRM to refresh your menus."))
        return self.action_open_pipeline()

    def action_open_pipeline(self):
        self.ensure_one()
        self.check_access("read")
        if not self.stage_ids:
            raise UserError(_("Configure at least one stage on this category before opening its pipeline."))
        action = self.env["ir.actions.actions"]._for_xml_id("crm.crm_lead_action_pipeline")
        # The native action contains literal defaults, not executable rules.
        context = dict(self.env.context, **literal_eval(action.get("context") or "{}"))
        context.update({
            "pipeline_category_scope_id": self.id,
            "default_pipeline_category_id": self.id,
        })
        if self.company_id:
            context["default_company_id"] = self.company_id.id
        action.update({
            "name": _("Pipeline: %(category)s", category=self.display_name),
            "domain": list(
                Domain(literal_eval(action.get("domain") or "[]"))
                & Domain("pipeline_category_id", "=", self.id)
            ),
            "context": context,
        })
        # Do not reload the unscoped CRM action when restoring this dynamic action.
        action.pop("id", None)
        action.pop("path", None)
        return action

    def action_open_stage_reorder(self):
        self.ensure_one()
        self.check_access("read")
        if not self.stage_ids:
            raise UserError(_("Configure at least one stage before reordering this pipeline."))
        action = self.env["ir.actions.actions"]._for_xml_id("crm.crm_stage_action")
        action.update({
            "name": _("Reorder Stages: %(category)s", category=self.display_name),
            "domain": [("id", "in", self.stage_ids.ids)],
            "context": {"create": False},
            "views": [(self.env.ref("kpability_pipeline_categories.crm_stage_view_list_reorder").id, "list")],
            "view_mode": "list",
        })
        action.pop("id", None)
        action.pop("path", None)
        return action
