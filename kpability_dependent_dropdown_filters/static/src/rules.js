import { Domain } from "@web/core/domain";
import { getFieldDomain } from "@web/model/relational_model/utils";

export function activeRules(record, name) {
    const company = record.data.company_id?.id || record.context?.allowed_company_ids?.[0];
    return (record.fields[name]?.dropdown_rules || [])
        .filter((rule) => rule.company_id === company)
        .flatMap((rule) => {
            try {
                return new Domain(rule.condition).contains(record.evalContext) ? [rule] : [];
            } catch {
                // An unavailable condition must not crash a business form or expose choices.
                return [{ ...rule, domain: [[0, "=", 1]], links: [], values: [] }];
            }
        });
}

export function ruleDomain(record, rules) {
    const domains = [];
    for (const rule of rules) {
        domains.push(rule.domain);
        for (const link of rule.links) {
            const raw = link.source === "id" ? record.resId : record.data[link.source];
            const value = raw && typeof raw === "object" ? raw.id : raw;
            if (value === false || value === undefined || value === null || value === "") {
                domains.push([[0, "=", 1]]);
            } else {
                domains.push([[link.match, link.operator, link.operator === "in" ? [value] : value]]);
            }
        }
    }
    return Domain.and(domains).toList();
}

export function dropdownDomain(record, name, nativeDomain) {
    return Domain.and([
        getFieldDomain(record, name, nativeDomain),
        ruleDomain(record, activeRules(record, name)),
    ]).toList();
}

export function selectionOptions(record, name, options) {
    const rules = activeRules(record, name);
    return rules.length
        ? options.filter(([value]) => rules.every((rule) => rule.values.includes(value)))
        : options;
}
