from odoo import SUPERUSER_ID, api

from odoo.addons.kpability_pipeline_categories.models.res_config_settings import PIPELINE_NAVIGATION_PARAMETER


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    params = env["ir.config_parameter"]
    # Preserve the incumbent navigation on upgrade, but never overwrite a saved
    # administrator choice (including an explicitly saved False).
    if not params.search_count([("key", "=", PIPELINE_NAVIGATION_PARAMETER)]):
        params.set_bool(PIPELINE_NAVIGATION_PARAMETER, True)
    env["crm.pipeline.category"].with_context(active_test=False).search([])._sync_pipeline_navigation()
