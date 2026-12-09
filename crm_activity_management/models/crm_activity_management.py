from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.safe_eval import safe_eval


class CrmActivityManagement(models.Model):
    _name = "crm.activity.management"
    _description = "Activity Management"
    _order = "n_sequence, id"
    _rec_name = "activity_type_id"

    n_sequence = fields.Integer(string="Sequence", default=10)
    active = fields.Boolean(default=True)
    activity_type_id = fields.Many2one(
        "mail.activity.type",
        string="Activity Type",
        required=True,
        ondelete="restrict",
        domain=["|", ("res_model", "=", False), ("res_model", "=", "crm.lead")],
    )
    stage_ids = fields.Many2many(
        "crm.stage",
        "crm_activity_management_stage_rel",
        "activity_management_id",
        "stage_id",
        string="Stages",
        required=True,
    )
    has_auto_create = fields.Boolean(
        string="Automatic Creation",
        help="Create this activity when a lead/opportunity enters a linked stage.",
    )
    e_required = fields.Selection(
        [
            ("none", "Optional"),
            ("always", "Required"),
            ("when", "Required When"),
        ],
        string="Requirement",
        required=True,
        default="none",
    )
    s_required_domain = fields.Char(
        string="Required When",
        help="Domain on the lead/opportunity. Used only when Requirement is "
             "Required When.",
    )

    @api.onchange("e_required")
    def _onchange_e_required(self):
        if self.e_required != "when":
            self.s_required_domain = False

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("e_required", "none") != "when":
                vals["s_required_domain"] = False
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        if "e_required" in vals and vals["e_required"] != "when":
            vals["s_required_domain"] = False
        return super().write(vals)

    @api.constrains("activity_type_id", "stage_ids")
    def _check_activity_type_stage_uniq(self):
        for record in self:
            if not record.activity_type_id or not record.stage_ids:
                continue
            duplicates = self.with_context(active_test=False).search([
                ("id", "!=", record.id),
                ("activity_type_id", "=", record.activity_type_id.id),
                ("stage_ids", "in", record.stage_ids.ids),
            ])
            overlap = (duplicates.stage_ids & record.stage_ids)
            if overlap:
                raise ValidationError(self.env._(
                    "Activity type \"%(activity)s\" is already configured for %(stages)s.",
                    activity=record.activity_type_id.display_name,
                    stages=", ".join(overlap.mapped("display_name")),
                ))

    @api.constrains("e_required", "s_required_domain")
    def _check_required_domain(self):
        for record in self:
            if record.e_required != "when":
                continue
            if not record.s_required_domain or record.s_required_domain == "[]":
                raise ValidationError(self.env._(
                    "Add a Required When condition, or set Requirement to "
                    "Required or Optional."
                ))
            try:
                domain = safe_eval(record.s_required_domain, {
                    "uid": self.env.uid,
                    "user": self.env.user,
                    "context": dict(self.env.context),
                })
            except Exception as exc:
                raise ValidationError(self.env._(
                    "Required When condition is invalid."
                )) from exc
            if not isinstance(domain, (list, tuple)):
                raise ValidationError(self.env._(
                    "Required When condition is invalid."
                ))

    def _matches_required_domain(self, lead):
        self.ensure_one()
        if self.e_required == "always":
            return True
        if self.e_required != "when":
            return False
        if not self.s_required_domain or self.s_required_domain == "[]":
            return False
        try:
            domain = safe_eval(self.s_required_domain, {
                "uid": self.env.uid,
                "user": self.env.user,
                "context": dict(self.env.context),
            })
        except Exception:
            return True
        try:
            return bool(lead.filtered_domain(domain))
        except Exception:
            return True
