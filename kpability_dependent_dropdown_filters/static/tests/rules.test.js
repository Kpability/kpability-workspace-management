import { expect, test } from "@odoo/hoot";
import { Domain } from "@web/core/domain";
import { activeRules, dropdownDomain, selectionOptions } from "../src/rules";

function record(rules, data = {}) {
    return {
        data: { company_id: { id: 1 }, parent_id: { id: 10 }, ...data },
        fields: { child_id: { dropdown_rules: rules, domain: [["active", "=", true]] } },
        evalContext: { is_company: true, ...data },
        context: { allowed_company_ids: [1] },
        resId: 5,
    };
}

const rule = {
    company_id: 1, condition: [], domain: [["is_company", "=", false]],
    links: [{ source: "parent_id", match: "parent_id", operator: "=" }],
    values: ["first"], dependencies: ["parent_id"],
};

test("native domain intersects static conditions and current parent", () => {
    const current = record([rule]);
    const domain = new Domain(dropdownDomain(current, "child_id"));
    expect(domain.contains({ active: true, is_company: false, parent_id: 10 })).toBe(true);
    expect(domain.contains({ active: false, is_company: false, parent_id: 10 })).toBe(false);
    expect(domain.contains({ active: true, is_company: false, parent_id: 20 })).toBe(false);
    current.data.parent_id = { id: 20 };
    expect(new Domain(dropdownDomain(current, "child_id"))
        .contains({ active: true, is_company: false, parent_id: 20 })).toBe(true);
});

test("missing parent offers no choices", () => {
    const current = record([rule], { parent_id: false });
    expect(new Domain(dropdownDomain(current, "child_id"))
        .contains({ active: true, is_company: false, parent_id: false })).toBe(false);
});

test("an unavailable condition fails closed without crashing the form", () => {
    const current = record([{ ...rule, condition: [["missing", "ilike", "value"]] }]);
    expect(new Domain(dropdownDomain(current, "child_id"))
        .contains({ active: true, is_company: false, parent_id: 10 })).toBe(false);
    expect(selectionOptions(current, "child_id", [["first", "First"]])).toEqual([]);
});

test("other company and unmet conditions leave native choices unchanged", () => {
    const current = record([{ ...rule, company_id: 2 },
        { ...rule, condition: [["is_company", "=", false]] }]);
    expect(activeRules(current, "child_id")).toEqual([]);
    expect(dropdownDomain(current, "child_id")).toEqual([["active", "=", true]]);
});

test("selection rules intersect without changing field metadata or saved value", () => {
    const rules = [{ ...rule, values: ["first", "second"] }, { ...rule, values: ["second"] }];
    const current = record(rules, { child_id: "first" });
    const choices = [["first", "First"], ["second", "Second"], ["third", "Third"]];
    expect(selectionOptions(current, "child_id", choices)).toEqual([["second", "Second"]]);
    expect(current.data.child_id).toBe("first");
    expect(choices).toHaveLength(3);
    expect(current.fields.child_id.dropdown_rules).toBe(rules);
});

test("empty selection whitelist offers no choices", () => {
    expect(selectionOptions(record([{ ...rule, values: [] }]), "child_id", [["first", "First"]]))
        .toEqual([]);
});

test("record ID and many-to-many relationships are supported", () => {
    const current = record([{ ...rule, domain: [],
        links: [{ source: "id", match: "partner_ids", operator: "in" }] }]);
    expect(dropdownDomain(current, "child_id"))
        .toEqual(["&", ["active", "=", true], ["partner_ids", "in", [5]]]);
});
