import { Component, t, useProps } from "@odoo/owl";
import { DomainSelector, domainSelectorProps } from "@web/core/domain_selector/domain_selector";
import { getDomainDisplayedOperators } from "@web/core/domain_selector/domain_selector_operator_editor";
import { registry } from "@web/core/registry";
import { getOperatorEditorInfo } from "@web/core/tree_editor/tree_editor_operator_editor";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

class DropdownConditionSelector extends DomainSelector {
    props = useProps({
        ...domainSelectorProps,
        recordFieldsOnly: t.boolean().optional(false),
    });

    getShowArchivedCheckBox() {
        return false;
    }

    getOperators(fieldDef) {
        const operators = getDomainDisplayedOperators(fieldDef);
        if (!this.props.recordFieldsOnly) {
            return operators;
        }
        // These conditions are evaluated against the open form, not a database search.
        return operators.filter((operator) => {
            if (["child_of", "parent_of", "any", "not any", "in range", "starts with"].includes(operator)) {
                return false;
            }
            return !["many2one", "many2many"].includes(fieldDef?.type)
                || !["ilike", "not ilike"].includes(operator);
        });
    }

    getDefaultOperator(fieldDef) {
        return this.getOperators(fieldDef)[0];
    }

    getOperatorEditorInfo(fieldDef) {
        return getOperatorEditorInfo(this.getOperators(fieldDef), fieldDef);
    }

    getPathEditorInfo(...args) {
        const info = super.getPathEditorInfo(...args);
        return {
            ...info,
            extractProps: (params) => ({
                ...info.extractProps(params),
                followRelation: !this.props.recordFieldsOnly,
            }),
        };
    }
}

export class DropdownConditionEditor extends Component {
    static template = "kpability_dependent_dropdown_filters.ConditionEditor";
    static components = { DropdownConditionSelector };
    props = useProps({
        ...standardFieldProps,
        modelField: t.string(),
        recordFieldsOnly: t.boolean().optional(false),
    });

    get resModel() {
        return this.props.record.data[this.props.modelField];
    }

    update(domain) {
        return this.props.record.update({ [this.props.name]: domain });
    }
}

registry.category("fields").add("dropdown_condition", {
    component: DropdownConditionEditor,
    supportedTypes: ["char"],
    additionalClasses: ["w-100"],
    extractProps: ({ options }) => ({
        modelField: options.model,
        recordFieldsOnly: Boolean(options.record_fields_only),
    }),
});
