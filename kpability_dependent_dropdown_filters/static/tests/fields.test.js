import { expect, queryAllTexts, test } from "@odoo/hoot";
import { clickSave, contains, defineModels, fields, models, mountView, onRpc } from "@web/../tests/web_test_helpers";
import "../src/fields";

class DropdownRecord extends models.Model {
    enabled = fields.Boolean();
    color = fields.Selection({
        selection: [["red", "Red"], ["blue", "Blue"], ["green", "Green"]],
        dropdown_rules: [{
            company_id: 1, condition: [["enabled", "=", true]], domain: [], links: [],
            values: ["blue"], dependencies: ["enabled"],
        }],
    });
    child_ids = fields.One2many({ relation: "dropdown.record", relation_field: "parent_id" });
    parent_id = fields.Many2one({ relation: "dropdown.record" });
    _records = [{ id: 1, enabled: true, color: "red", child_ids: [2] }, { id: 2, parent_id: 1 }];
}
defineModels([DropdownRecord]);

test("selection filters choices, keeps a stale value, and does not block saving", async () => {
    onRpc("web_save", ({ args }) => {
        expect(args[1].color).toBe(undefined);
        expect.step("saved");
    });
    await mountView({
        type: "form", resModel: "dropdown.record", resId: 1,
        arch: `<form><field name="enabled"/><field name="color"/>
            <field name="child_ids"><list><field name="color"/></list></field></form>`,
    });
    expect(".o_field_widget[name=color] [role=status]").toHaveText(
        "This selection is no longer available. Clear it or choose another."
    );
    expect(".o_field_widget[name=color] input").toHaveValue("Red");
    await contains(".o_field_widget[name=color] input").click();
    expect(queryAllTexts(".o_select_menu_item")).toEqual(["Red", "Blue"]);
    expect(".o_select_menu_item:first").toHaveClass("text-muted");
    await contains(".o_field_widget[name=enabled] input").click();
    await clickSave();
    expect.verifySteps(["saved"]);
});

test("selection rules react to the current record, not the saved record", async () => {
    await mountView({
        type: "form", resModel: "dropdown.record", resId: 1,
        arch: `<form><field name="enabled"/><field name="color"/></form>`,
    });
    await contains(".o_field_widget[name=enabled] input").click();
    expect(".o_field_widget[name=color] [role=status]").toHaveCount(0);
    await contains(".o_field_widget[name=color] input").click();
    expect(queryAllTexts(".o_select_menu_item")).toEqual(["Red", "Blue", "Green"]);
});
