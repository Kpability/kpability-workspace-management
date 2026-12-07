import { onWillUnmount, proxy } from "@odoo/owl";
import { Domain } from "@web/core/domain";
import { _t } from "@web/core/l10n/translation";
import { useService } from "@web/core/utils/hooks";
import { patch } from "@web/core/utils/patch";
import { useRecordObserver } from "@web/model/relational_model/utils";
import { BadgesSelectionField } from "@web/views/fields/badges_selection/badges_selection_field";
import { Field } from "@web/views/fields/field";
import { RadioField } from "@web/views/fields/radio/radio_field";
import { SelectionField } from "@web/views/fields/selection/selection_field";
import { StateSelectionField } from "@web/views/fields/state_selection/state_selection_field";
import { StatusBarField } from "@web/views/fields/statusbar/statusbar_field";
import { activeRules, dropdownDomain, selectionOptions } from "./rules";

patch(Field.prototype, {
    setup() {
        super.setup();
        this.dropdownState = proxy({ warning: false });
        const orm = useService("orm");
        let generation = 0;
        let previous;
        onWillUnmount(() => generation++);
        useRecordObserver(async (record) => {
            const name = this.props.name;
            const rules = activeRules(record, name);
            const field = record.fields[name];
            if (!rules.length || !["many2one", "selection"].includes(field.type)) {
                generation++;
                previous = undefined;
                this.dropdownState.warning = false;
                return;
            }
            const selected = record.data[name];
            const selectedValue = field.type === "many2one" ? selected?.id || false : selected;
            const domain = field.type === "many2one"
                ? this.fieldComponentProps.domain()
                : [];
            const key = JSON.stringify([record.id, name, selectedValue, rules, domain]);
            if (key === previous) {
                return;
            }
            previous = key;
            const current = ++generation;
            this.dropdownState.warning = false;
            if (!rules.length || !selected) {
                return;
            }
            let eligible = true;
            if (field.type === "selection") {
                eligible = selectionOptions(record, name, field.selection)
                    .some(([value]) => value === selected);
            } else if (field.type === "many2one" && selected.id) {
                try {
                    eligible = await orm.searchCount(field.relation,
                        Domain.and([domain, [["id", "=", selected.id]]]).toList(), { limit: 1 });
                } catch {
                    // A failed request must not turn a display-only rule into a save blocker.
                    eligible = true;
                }
            }
            if (current === generation && !eligible) {
                this.dropdownState.warning = _t(
                    "This selection is no longer available. Clear it or choose another."
                );
            }
        });
    },
    get fieldComponentProps() {
        const props = super.fieldComponentProps;
        const { record, name } = this.props;
        if (record.fields[name]?.type !== "many2one" || !activeRules(record, name).length) {
            return props;
        }
        const result = { ...props, domain: () => dropdownDomain(record, name, props.domain) };
        // Preserve each native widget's props and behavior; do not introduce unknown props.
        for (const key of ["canCreate", "canQuickCreate", "canCreateEdit"]) {
            if (key in result) {
                result[key] = false;
            }
        }
        return result;
    },
});

patch(SelectionField.prototype, {
    get options() {
        const options = super.options;
        return this.type === "selection"
            ? selectionOptions(this.props.record, this.props.name, options) : options;
    },
    get string() {
        if (this.type === "selection") {
            return this.props.record.fields[this.props.name].selection
                .find(([value]) => value === this.props.record.data[this.props.name])?.[1] || "";
        }
        return super.string;
    },
    get choices() {
        const choices = super.choices;
        if (this.type === "selection") {
            const labels = new Map(this.props.record.fields[this.props.name].selection);
            return choices.map((choice) => ({ ...choice, label: labels.get(choice.value) || choice.label }));
        }
        return choices;
    },
});

patch(RadioField.prototype, {
    get items() {
        const options = super.items;
        return this.props.record.fields[this.props.name].type === "selection"
            ? selectionOptions(this.props.record, this.props.name, options) : options;
    },
});

patch(BadgesSelectionField.prototype, {
    get options() {
        return selectionOptions(this.props.record, this.props.name, super.options);
    },
    get string() {
        return super.string || this.props.record.fields[this.props.name].selection
            .find(([value]) => value === this.props.record.data[this.props.name])?.[1] || "";
    },
});

patch(StateSelectionField.prototype, {
    get options() {
        return selectionOptions(this.props.record, this.props.name, super.options);
    },
    get currentValue() {
        return this.props.record.data[this.props.name] || this.options[0]?.[0] || false;
    },
    get label() {
        if (!activeRules(this.props.record, this.props.name).length) {
            return super.label;
        }
        return this.props.record.data[`legend_${this.currentValue}`]
            || this.props.record.fields[this.props.name].selection
             .find(([value]) => value === this.currentValue)?.[1] || "";
    },
    async updateRecord(value) {
        // Native keyboard commands can outlive the condition under which they
        // were registered. Filter that UI action too, never the ORM assignment.
        if (this.options.some(([option]) => option === value)) {
            return super.updateRecord(value);
        }
    },
});

patch(StatusBarField.prototype, {
    getAllItems() {
        const items = super.getAllItems();
        if (this.props.record.fields[this.props.name].type !== "selection") {
            return items;
        }
        const allowed = new Set(selectionOptions(this.props.record, this.props.name,
            this.props.record.fields[this.props.name].selection).map(([value]) => value));
        return items.filter((item) => item.isSelected || allowed.has(item.value));
    },
});
