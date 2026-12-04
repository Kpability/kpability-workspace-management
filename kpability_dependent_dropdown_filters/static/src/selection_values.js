import { Component, onWillUnmount, proxy, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { SelectMenu } from "@web/core/select_menu/select_menu";
import { useService } from "@web/core/utils/hooks";
import { useRecordObserver } from "@web/model/relational_model/utils";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

export class DropdownSelectionValues extends Component {
    static template = "kpability_dependent_dropdown_filters.SelectionValues";
    static components = { SelectMenu };
    props = useProps(standardFieldProps);

    setup() {
        this.state = proxy({ choices: [], loading: false, error: false });
        const orm = useService("orm");
        let previous;
        let generation = 0;
        onWillUnmount(() => generation++);
        useRecordObserver(async (record) => {
            const { model_name: model, field_name: field, field_type: type } = record.data;
            const key = JSON.stringify([model, field, type]);
            if (key === previous) {
                return;
            }
            previous = key;
            const current = ++generation;
            this.state.choices = [];
            this.state.error = false;
            if (!model || !field || type !== "selection") {
                this.state.loading = false;
                return;
            }
            this.state.loading = true;
            try {
                const fields = await orm.call(model, "fields_get", [[field]], { attributes: ["selection"] });
                if (generation === current) {
                    this.state.choices = (fields[field]?.selection || [])
                        .map(([value, label]) => ({ value, label }));
                }
            } catch {
                if (generation === current) {
                    this.state.error = true;
                }
            } finally {
                if (generation === current) {
                    this.state.loading = false;
                }
            }
        });
    }
    get values() {
        try {
            return JSON.parse(this.props.record.data[this.props.name] || "[]");
        } catch {
            return [];
        }
    }
    select(values) {
        this.props.record.update({ [this.props.name]: JSON.stringify(values) });
    }
}

registry.category("fields").add("dropdown_selection_values", {
    component: DropdownSelectionValues,
    supportedTypes: ["char"],
});
