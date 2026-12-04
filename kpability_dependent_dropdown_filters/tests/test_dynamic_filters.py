from lxml import etree

from odoo import Command
from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestDynamicFilters(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Filters = cls.env["dropdown.filters"]
        cls.partner_model = cls.env["ir.model"]._get("res.partner")

    def _field(self, name, model="res.partner"):
        return self.env["ir.model.fields"]._get(model, name)

    def _rule(self, **values):
        return self.Filters.create({
            "s_name": "Dynamic test", "model_id": self.partner_model.id,
            "field_id": self._field("state_id").id,
            "active": True, **values,
        })

    def test_any_many2one_without_catalog_or_companion(self):
        rule = self._rule(dependency_ids=[Command.create({
            "source_field_id": self._field("country_id").id,
            "match_field_id": self._field("country_id", "res.country.state").id,
        })])
        self.assertFalse(rule.adapter_id)
        metadata = self.Filters._frontend_rules("res.partner")
        entry = next(item for item in metadata if item["field"] == "state_id")
        self.assertEqual(entry["links"], [{"source": "country_id", "match": "country_id", "operator": "="}])
        self.assertIn("country_id", entry["dependencies"])

    def test_selection_uses_native_choices_and_conditions(self):
        self._rule(
            field_id=self._field("type").id, selection_values='["contact", "invoice"]',
            condition_domain="[('is_company', '=', True)]",
        )
        entry = next(item for item in self.Filters._frontend_rules("res.partner") if item["field"] == "type")
        self.assertEqual(entry["values"], ["contact", "invoice"])
        self.assertEqual(entry["dependencies"], ["is_company"])

    def test_multiple_rules_can_intersect_same_field(self):
        self._rule()
        self._rule(filter_domain="[('name', 'ilike', 'A')]")
        self.assertEqual(sum(
            item["field"] == "state_id" for item in self.Filters._frontend_rules("res.partner")
        ), 2)

    def test_model_field_and_selection_values_are_checked(self):
        cases = [
            {"field_id": self._field("name").id},
            {"field_id": self._field("name", "res.country").id},
            {"field_id": self._field("type").id, "selection_values": '["invented"]'},
            {"filter_domain": "__import__('os').system('false')"},
            {"filter_domain": "[('not_a_real_field', '=', True)]"},
            {"condition_domain": "[('country_id.code', '=', 'US')]"},
            {"condition_domain": "[('parent_id', 'child_of', [1])]"},
            {"condition_domain": "[('country_id', 'ilike', 'USA')]"},
        ]
        for values in cases:
            with self.subTest(values=values), self.assertRaises(ValidationError), self.cr.savepoint():
                self._rule(**values)

    def test_matching_relation_types_are_checked(self):
        with self.assertRaises(ValidationError), self.cr.savepoint():
            self._rule(dependency_ids=[Command.create({
                "source_field_id": self._field("parent_id").id,
                "match_field_id": self._field("country_id", "res.country.state").id,
            })])

    def test_inactive_rules_do_not_reach_client(self):
        self._rule(active=False)
        self.assertFalse(self.Filters._frontend_rules("res.partner"))

    def test_dependencies_added_per_response_without_permanent_view(self):
        self._rule(condition_domain="[('is_company', '=', True)]", dependency_ids=[Command.create({
            "source_field_id": self._field("country_id").id,
            "match_field_id": self._field("country_id", "res.country.state").id,
        })])
        view = self.env["ir.ui.view"].create({
            "name": "dynamic.dropdown.test", "type": "form", "model": "res.partner",
            "arch": '<form><field name="name"/><field name="state_id"/></form>',
        })
        result = self.env["res.partner"].get_views([(view.id, "form")])
        arch = etree.fromstring(result["views"]["form"]["arch"])
        self.assertTrue(arch.xpath("//field[@name='is_company'][@invisible='1']"))
        self.assertNotIn("country_id", view.arch_db)
        self.assertIn("dropdown_rules", result["models"]["res.partner"]["fields"]["state_id"])

    def test_private_condition_is_not_disclosed_and_fails_closed(self):
        self._rule(condition_domain="[('partner_share', '=', True)]")
        user = new_test_user(self.env, login="dynamic_dropdown_reader", groups="base.group_user")
        model = self.env["res.partner"].with_user(user)
        # Simulate a field hidden by another add-on's field-level groups.
        from unittest.mock import patch
        field = model._fields["partner_share"]
        with patch.object(field, "groups", "base.group_system"):
            rules = self.Filters.with_user(user)._frontend_rules("res.partner")
        self.assertEqual(rules[0]["condition"], [])
        self.assertEqual(rules[0]["domain"], [(0, "=", 1)])
        self.assertEqual(rules[0]["dependencies"], [])

    def test_no_business_write_when_configuration_changes(self):
        partner = self.env["res.partner"].create({"name": "Preserved dynamic record"})
        before = (partner.write_date, partner.write_uid, partner.country_id, partner.state_id)
        rule = self._rule()
        rule.write({"active": False, "filter_domain": "[('name', '=', 'Not available')]"})
        self.assertEqual(before, (partner.write_date, partner.write_uid, partner.country_id, partner.state_id))

    def test_user_access_group_includes_inherited_membership(self):
        group = self.env["res.groups"].create({"name": "Dropdown role"})
        manager = self.env["res.groups"].create({
            "name": "Dropdown manager", "implied_ids": [Command.link(group.id)],
        })
        eligible = new_test_user(self.env, login="dynamic_dropdown_manager")
        eligible.group_ids = [Command.link(manager.id)]
        other = new_test_user(self.env, login="dynamic_dropdown_other")
        rule = self._rule(
            field_id=self._field("user_id").id,
            required_group_ids=[Command.link(group.id)],
        )
        choices = self.env["res.users"].search(rule._configured_domain())
        self.assertIn(eligible, choices)
        self.assertNotIn(other, choices)
        metadata = self.Filters.with_user(other)._frontend_rules("res.partner")
        entry = next(item for item in metadata if item["field"] == "user_id")
        self.assertNotEqual(entry["domain"], [(0, "=", 1)])
        self.assertIn(eligible, self.env["res.users"].with_user(other).search(entry["domain"]))
