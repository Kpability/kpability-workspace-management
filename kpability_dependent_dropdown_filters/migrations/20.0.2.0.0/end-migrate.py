from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    # Wait for companion modules to supply their previous binding definitions.
    # Configuration only. Do not rewrite a lead, contact, or their audit fields.
    api.Environment(cr, SUPERUSER_ID, {})["dropdown.filters"]._migrate_legacy_rules()
