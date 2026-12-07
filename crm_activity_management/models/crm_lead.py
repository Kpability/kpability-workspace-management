from odoo import api, models
from odoo.exceptions import UserError


class CrmLead(models.Model):
    _inherit = "crm.lead"

    @api.model_create_multi
    def create(self, vals_list):
        leads = super().create(vals_list)
        if not self.env.context.get("skip_crm_activity_management"):
            leads.filtered("stage_id")._apply_activity_management_auto_create()
        return leads

    def write(self, vals):
        stage_before = {lead.id: lead.stage_id for lead in self}
        entered_at = {lead.id: lead.date_last_stage_update for lead in self}
        required_before = {}
        if not self.env.context.get("skip_crm_activity_management"):
            configs_by_stage = self._activity_management_configs_by_stage(
                self.stage_id
            )
            for lead in self:
                configs = configs_by_stage.get(
                    lead.stage_id.id, self.env["crm.activity.management"]
                )
                required_before[lead.id] = configs.filtered(
                    lambda config, lead=lead: config._matches_required_domain(lead)
                )
        res = super().write(vals)
        if self.env.context.get("skip_crm_activity_management"):
            return res
        changed = self.filtered(
            lambda lead: stage_before.get(lead.id) != lead.stage_id
        )
        for lead in changed:
            old_stage = stage_before.get(lead.id)
            if old_stage:
                lead._check_activity_management_completed(
                    required_before.get(lead.id, self.env["crm.activity.management"]),
                    old_stage,
                    entered_at.get(lead.id),
                )
        changed._apply_activity_management_auto_create()
        return res

    def _activity_management_configs_by_stage(self, stages):
        grouped = {}
        if not stages:
            return grouped
        configs = self.env["crm.activity.management"].sudo().search([
            ("stage_ids", "in", stages.ids),
        ])
        for config in configs:
            for stage in config.stage_ids:
                grouped.setdefault(stage.id, self.env["crm.activity.management"])
                grouped[stage.id] |= config
        return grouped

    def _check_activity_management_completed(self, configs, stage, entered_at):
        self.ensure_one()
        Activity = self.env["mail.activity"].sudo()
        for config in configs:
            open_activities = Activity.search_count([
                ("res_model", "=", "crm.lead"),
                ("res_id", "=", self.id),
                ("activity_type_id", "=", config.activity_type_id.id),
                ("active", "=", True),
            ])
            done_domain = [
                ("res_model", "=", "crm.lead"),
                ("res_id", "=", self.id),
                ("activity_type_id", "=", config.activity_type_id.id),
                ("active", "=", False),
                ("date_done", "!=", False),
            ]
            if entered_at:
                done_domain.append(("write_date", ">=", entered_at))
            done_activities = Activity.with_context(active_test=False).search_count(
                done_domain
            )
            if open_activities or not done_activities:
                raise UserError(self.env._(
                    "Complete required activity \"%(activity)s\" before "
                    "leaving stage \"%(stage)s\".",
                    activity=config.activity_type_id.display_name,
                    stage=stage.display_name,
                ))

    def _apply_activity_management_auto_create(self):
        Activity = self.env["mail.activity"].sudo()
        configs_by_stage = self._activity_management_configs_by_stage(self.stage_id)
        for lead in self:
            if not lead.stage_id:
                continue
            configs = configs_by_stage.get(
                lead.stage_id.id, self.env["crm.activity.management"]
            ).filtered("has_auto_create")
            for config in configs:
                existing = Activity.search_count([
                    ("res_model", "=", "crm.lead"),
                    ("res_id", "=", lead.id),
                    ("activity_type_id", "=", config.activity_type_id.id),
                    ("active", "=", True),
                ])
                if existing:
                    continue
                lead.activity_schedule(
                    activity_type_id=config.activity_type_id.id,
                    user_id=(lead.user_id or self.env.user).id,
                )
