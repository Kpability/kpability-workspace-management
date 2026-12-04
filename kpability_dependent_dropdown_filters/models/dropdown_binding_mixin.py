from odoo import models


class DropdownBindingMixin(models.AbstractModel):
    _name = "dropdown.binding.mixin"
    _description = "Legacy Dropdown Field Compatibility"

    def _dropdown_field_names(self):
        return ()

    # Intentionally no create/write hooks. These are UI filters, not database
    # invariants. Keep the mixin name so existing companion modules upgrade safely.
