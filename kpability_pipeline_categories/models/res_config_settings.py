from odoo import fields, models
from odoo.exceptions import AccessError


PIPELINE_NAVIGATION_PARAMETER = "kpability_pipeline_categories.navigation_enabled"


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    pipeline_categories_enabled = fields.Boolean(
        string="Pipeline Categories",
        config_parameter=PIPELINE_NAVIGATION_PARAMETER,
        groups="base.group_system",
        help="Show category configuration and category pipelines in the CRM menus. "
             "Turning this off keeps all categories, mappings and opportunities.",
    )

    def set_values(self):
        # Also protect direct RPC calls, not just the native execute() entry point.
        if not self.env.is_system():
            raise AccessError(self.env._("Only administrators can change the settings"))
        return super().set_values()
