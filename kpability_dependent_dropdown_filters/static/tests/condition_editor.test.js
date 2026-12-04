import { expect, test } from "@odoo/hoot";
import { Domain } from "@web/core/domain";
import {
    clickSave, contains, defineModels, fields, models, mountView, onRpc, serverState,
} from "@web/../tests/web_test_helpers";
import "../src/condition_editor";

class ChoiceRecord extends models.Model {
    name = fields.Char();
    enabled = fields.Boolean();
}

class ChoiceConfiguration extends models.Model {
    model_name = fields.Char();
    target_model = fields.Char();
    condition_domain = fields.Char();
    filter_domain = fields.Char();
    _records = [{
        id: 1, model_name: "choice.record", target_model: "choice.record",
        condition_domain: '[["enabled", "=", True]]',
        filter_domain: '[["name", "ilike", "Red"]]',
    }];
}

defineModels([ChoiceRecord, ChoiceConfiguration]);

test("conditional choices use visual controls, not a code editor, even in debug mode", async () => {
    serverState.debug = "1";
    onRpc("web_save", ({ args }) => {
        expect(new Domain(args[1].filter_domain).toList()).toEqual([["name", "ilike", "Blue"]]);
        expect.step("saved visual choices");
    });
    await mountView({
        type: "form", resModel: "choice.configuration", resId: 1,
        arch: `<form>
            <field name="model_name" invisible="1"/>
            <field name="target_model" invisible="1"/>
            <field name="condition_domain" widget="dropdown_condition"
                options="{'model': 'model_name', 'record_fields_only': True}"/>
            <field name="filter_domain" widget="dropdown_condition" options="{'model': 'target_model'}"/>
        </form>`,
    });
    expect(".o_domain_selector").toHaveCount(2);
    expect(".o_model_field_selector").toHaveCount(2);
    expect(".o_domain_selector_debug_container, textarea").toHaveCount(0);
    await contains(
        ".o_field_widget[name=filter_domain] .o_tree_editor_condition > .o_tree_editor_editor:nth-child(3) input"
    ).edit("Blue");
    await clickSave();
    expect.verifySteps(["saved visual choices"]);
});

test("conditional choices guide users before a model is chosen", async () => {
    ChoiceConfiguration._records[0].model_name = false;
    await mountView({
        type: "form", resModel: "choice.configuration", resId: 1,
        arch: `<form>
            <field name="model_name" invisible="1"/>
            <field name="condition_domain" widget="dropdown_condition"
                options="{'model': 'model_name', 'record_fields_only': True}"/>
        </form>`,
    });
    expect(".o_field_widget[name=condition_domain]").toHaveText("Choose a model and field first.");
    expect(".o_domain_selector").toHaveCount(0);
});
