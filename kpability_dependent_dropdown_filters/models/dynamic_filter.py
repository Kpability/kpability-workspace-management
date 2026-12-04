import ast
import json

from odoo import Command, api, fields, models
from odoo.exceptions import ValidationError
from odoo.fields import Domain


def literal_domain(value):
    """The visual domain editor stores literals, never executable Python."""
    try:
        domain = ast.literal_eval(value or "[]")
        if not isinstance(domain, (list, tuple)):
            raise ValueError
        return Domain(domain)
    except (ValueError, SyntaxError, TypeError) as error:
        raise ValidationError("Use the condition editor to enter a valid filter.") from error


class DynamicDropdownFilter(models.Model):
    _inherit = "dropdown.filters"
    _order = "company_id, model_name, field_name, id"

    model_id = fields.Many2one("ir.model", string="Model", ondelete="cascade")
    model_name = fields.Char(related="model_id.model", string="Model Name", store=True, index=True)
    field_id = fields.Many2one(
        "ir.model.fields", string="Field", ondelete="cascade",
        domain="[('model_id', '=', model_id), ('ttype', 'in', ['many2one', 'selection'])]",
    )
    field_type = fields.Selection(related="field_id.ttype", store=True)
    field_name = fields.Char(related="field_id.name", store=True)
    target_model = fields.Char(related="field_id.relation", store=True)
    condition_domain = fields.Char(
        string="When", default="[]",
        help="Conditions on the open record. An empty condition applies to every record.",
    )
    filter_domain = fields.Char(
        string="Show These Choices", default="[]",
        help="Conditions on the choices, added to Odoo's existing domain and access rules.",
    )
    selection_values = fields.Char(
        string="Available Choices", default="[]",
        help="Select the choices to offer. An empty list offers no choices while this rule applies.",
    )
    dependency_ids = fields.One2many(
        "dropdown.filter.dependency", "filter_id", string="Linked Fields",
    )
    required_group_ids = fields.Many2many(
        "res.groups", string="Users With Access",
        help="For user choices: offer users with any selected access group, including inherited access.",
    )

    @api.onchange("model_id")
    def _onchange_model(self):
        self.adapter_id = False
        self.field_id = False
        self.condition_domain = "[]"
        self.dependency_ids = [Command.clear()]

    @api.onchange("field_id")
    def _onchange_field(self):
        self.adapter_id = False
        self.filter_domain = "[]"
        self.selection_values = "[]"
        self.dependency_ids = [Command.clear()]
        self.required_group_ids = [Command.clear()]
        if self.target_model == "res.users":
            self.filter_domain = "[('active', '=', True), ('share', '=', False)]"
            sales_group = self.env.ref("sales_team.group_sale_salesman", raise_if_not_found=False)
            if sales_group:
                self.required_group_ids = [Command.set(sales_group.ids)]

    @api.model
    def _legacy_values(self, adapter):
        definition = adapter._definitions().get(adapter.s_key, {})
        model_name, field_name = definition.get("model"), definition.get("child")
        if not model_name or not field_name:
            return {}
        values = {
            "model_id": self.env["ir.model"]._get_id(model_name),
            "field_id": self.env["ir.model.fields"]._get(model_name, field_name).id,
            "filter_domain": repr(definition.get("candidate_domain", [])),
        }
        if definition.get("parent"):
            target = self.env[model_name]._fields[field_name].comodel_name
            values["dependency_ids"] = [Command.create({
                "source_field_id": self.env["ir.model.fields"]._get(
                    model_name, definition["parent"],
                ).id,
                "match_field_id": self.env["ir.model.fields"]._get(
                    target, definition["inverse"],
                ).id,
            })]
        return values

    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [
            {**self._legacy_values(self.env["dropdown.adapter"].browse(vals["adapter_id"])), **vals}
            if vals.get("adapter_id") and not vals.get("model_id") else vals
            for vals in vals_list
        ]
        return super().create(vals_list)

    def _migrate_legacy_rules(self):
        for rule in self.with_context(active_test=False).search([
            ("adapter_id", "!=", False), ("model_id", "=", False),
        ]):
            rule.write(rule._legacy_values(rule.adapter_id))
            definition = rule.adapter_id._definitions()[rule.adapter_id.s_key]
            parent = definition.get("parent")
            if parent and parent != "id" and definition.get("parent_domain"):
                field = self.env["ir.model.fields"]._get(rule.model_name, parent)
                if not self.with_context(active_test=False).search_count([
                    ("company_id", "=", rule.company_id.id), ("field_id", "=", field.id),
                ]):
                    self.create({
                        "s_name": f"{rule.s_name}: {field.field_description}",
                        "company_id": rule.company_id.id, "model_id": rule.model_id.id,
                        "field_id": field.id, "active": rule.active,
                        "filter_domain": repr(definition["parent_domain"]),
                    })

    @api.constrains(
        "model_id", "field_id", "condition_domain", "filter_domain",
        "selection_values", "required_group_ids", "dependency_ids",
    )
    def _check_dynamic_configuration(self):
        for rule in self:
            if not rule.model_id or not rule.field_id:
                raise ValidationError(self.env._("Choose a model and a dropdown field."))
            if rule.field_id.model_id != rule.model_id or rule.field_type not in ("many2one", "selection"):
                raise ValidationError(self.env._("Choose a Many2one or Selection field from this model."))
            condition = literal_domain(rule.condition_domain)
            if any("." in item.field_expr or item.operator in (
                       "any", "not any", "any!", "not any!", "child_of", "parent_of",
                   )
                   for item in condition.iter_conditions()):
                raise ValidationError(self.env._(
                    "Under When, choose fields on this record. Use Link to another dropdown for relationships."
                ))
            try:
                condition.optimize(self.env[rule.model_name])
                for item in condition.iter_conditions():
                    if "like" in item.operator and self.env[rule.model_name]._fields[
                        item.field_expr
                    ].type not in ("char", "text", "html", "selection"):
                        raise ValueError("Text comparisons need a text field")
                if rule.field_type == "many2one":
                    literal_domain(rule.filter_domain).optimize(self.env[rule.target_model])
            except (ValueError, KeyError) as error:
                raise ValidationError(self.env._("Choose valid fields and conditions for this model.")) from error
            if rule.field_type == "selection":
                try:
                    values = json.loads(rule.selection_values or "[]")
                except (ValueError, TypeError) as error:
                    raise ValidationError(self.env._("Choose valid selection values.")) from error
                available = dict(self.env[rule.model_name]._fields[
                    rule.field_name
                ]._description_selection(self.env))
                if not isinstance(values, list) or any(
                    not isinstance(value, str) or value not in available for value in values
                ):
                    raise ValidationError(self.env._("Choose values from this field's selection."))
                if rule.dependency_ids or rule.required_group_ids:
                    raise ValidationError(self.env._(
                        "Use When for a Selection field. Record relationships apply to Many2one fields."
                    ))
            if rule.required_group_ids and rule.target_model != "res.users":
                raise ValidationError(self.env._("Users With Access applies only to user choices."))
            rule.dependency_ids._check_fields()

    def _configured_domain(self):
        self.ensure_one()
        domain = literal_domain(self.filter_domain)
        if self.required_group_ids:
            domain &= Domain("all_group_ids", "in", self.required_group_ids.ids)
        return domain

    @api.model
    def _domain_fields(self, model_name, domain):
        """Collect readable root fields; never expose private fields via rule metadata."""
        needed = set()
        for item in domain.iter_conditions():
            field_name, operator, value = item.field_expr, item.operator, item.value
            model = self.env[model_name]
            for index, part in enumerate(field_name.split(".")):
                if part not in model.fields_get([part]):
                    return None
                field = model._fields[part]
                if index == 0:
                    needed.add(part)
                if field.relational:
                    model = self.env[field.comodel_name]
            if operator in ("any", "not any"):
                if self._domain_fields(model._name, Domain(value)) is None:
                    return None
        return needed

    @api.model
    def _frontend_rules(self, model_name):
        if not self.env.user.has_group("base.group_user"):
            return []
        model = self.env[model_name]
        readable = model.fields_get()
        result = []
        rules = self.search([("active", "=", True), ("model_name", "=", model_name)])
        for rule in rules:
            if rule.field_name not in readable:
                continue
            condition = literal_domain(rule.condition_domain)
            needed = self._domain_fields(model_name, condition)
            domain = rule._configured_domain() if rule.field_type == "many2one" else Domain.TRUE
            allowed = needed is not None and (
                rule.field_type != "many2one"
                or self._domain_fields(rule.target_model, domain) is not None
            )
            links = []
            for link in rule.dependency_ids:
                source, match = link.source_name, link.match_name
                if source not in readable or match not in self.env[rule.target_model].fields_get([match]):
                    allowed = False
                links.append({
                    "source": source, "match": match,
                    "operator": "in" if link.match_type == "many2many" else "=",
                })
                if source != "id":
                    (needed if needed is not None else set()).add(source)
            result.append({
                "company_id": rule.company_id.id,
                "field": rule.field_name,
                "condition": list(condition) if allowed else [],
                "domain": list(domain) if allowed else list(Domain.FALSE),
                "values": json.loads(rule.selection_values or "[]") if allowed else [],
                "links": links if allowed else [],
                "dependencies": sorted(needed or ()) if allowed else [],
            })
        return result


class DropdownDependency(models.Model):
    _name = "dropdown.filter.dependency"
    _description = "Dropdown Choice Relationship"

    filter_id = fields.Many2one("dropdown.filters", required=True, ondelete="cascade")
    company_id = fields.Many2one(related="filter_id.company_id", store=True)
    model_id = fields.Many2one(related="filter_id.model_id")
    target_model = fields.Char(related="filter_id.target_model")
    source_field_id = fields.Many2one(
        "ir.model.fields", string="Record Field", required=True, ondelete="cascade",
        domain="[('model_id', '=', model_id), ('ttype', 'in', ['many2one', 'selection', 'integer'])]",
    )
    match_field_id = fields.Many2one(
        "ir.model.fields", string="Choice Field", required=True, ondelete="cascade",
        domain="[('model', '=', target_model)]",
    )
    # Public configuration metadata, not access to ir.model.fields for ordinary users.
    source_name = fields.Char(related="source_field_id.name", string="Record Field Name", store=True)
    match_name = fields.Char(related="match_field_id.name", string="Choice Field Name", store=True)
    match_type = fields.Selection(related="match_field_id.ttype", store=True)

    @api.constrains("filter_id", "source_field_id", "match_field_id")
    def _check_fields(self):
        for link in self:
            rule, source, match = link.filter_id, link.source_field_id, link.match_field_id
            if source.model_id != rule.model_id or match.model != rule.target_model:
                raise ValidationError(self.env._("Choose fields from the record and its available choices."))
            compatible = (
                source.ttype == "many2one" and match.ttype in ("many2one", "many2many")
                and source.relation == match.relation
            ) or source.ttype == match.ttype and source.ttype in ("selection", "integer")
            # The record's own ID can match a foreign key back to this model.
            compatible |= source.name == "id" and match.ttype in ("many2one", "many2many") \
                and match.relation == rule.model_name
            if not compatible:
                raise ValidationError(self.env._("These fields must refer to the same kind of value."))
            if source.name == rule.field_name:
                raise ValidationError(self.env._("A dropdown cannot depend on itself."))
