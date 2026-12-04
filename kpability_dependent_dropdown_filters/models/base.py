from lxml import etree

from odoo import api, models


class Base(models.AbstractModel):
    _inherit = "base"

    @api.model
    def get_view(self, view_id=None, view_type="form", **options):
        result = super().get_view(view_id, view_type, **options)
        if view_type not in ("form", "list", "kanban") or not self.env.user.has_group("base.group_user"):
            return result
        # Run after Odoo's cached postprocessing, never alter a cached architecture
        # or install permanent inherited views on the chosen business model.
        root = etree.fromstring(result["arch"])
        models_fields = {name: set(names) for name, names in result["models"].items()}

        def annotate(arch, model_name):
            model = self.env[model_name]
            rules = self.env["dropdown.filters"]._frontend_rules(model_name)
            readable = model.fields_get()
            dependencies = {name for rule in rules for name in rule["dependencies"]}
            if rules and "company_id" in readable:
                dependencies.add("company_id")
            present = {node.get("name") for node in arch.xpath(".//field[not(ancestor::field)]")}
            for name in sorted(dependencies - present - {"id"}):
                if name in readable:
                    etree.SubElement(arch, "field", name=name, invisible="1", readonly="1")
                    models_fields.setdefault(model_name, set()).add(name)
            for node in arch.xpath(".//field[not(ancestor::field)]"):
                field = model._fields.get(node.get("name"))
                if field and field.type in ("one2many", "many2many"):
                    for child in node:
                        if child.tag in ("form", "list", "kanban"):
                            annotate(child, field.comodel_name)

        annotate(root, self._name)
        result["arch"] = etree.tostring(root, encoding="unicode")
        result["models"] = {name: tuple(names) for name, names in models_fields.items()}
        return result

    @api.model
    def get_views(self, views, options=None):
        result = super().get_views(views, options)
        for name, model in result["models"].items():
            for rule in self.env["dropdown.filters"]._frontend_rules(name):
                field = model["fields"].get(rule["field"])
                if field is not None:
                    field.setdefault("dropdown_rules", []).append(rule)
        return result
