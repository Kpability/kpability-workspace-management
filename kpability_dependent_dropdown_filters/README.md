# Dependent Dropdown Filters

**Configure dropdown choices and relationships in Odoo—without writing another adapter.**

Choose a model and any Many2one or Selection field. Use visual conditions to restrict its choices, and connect it to other fields on the same record.

These are **front-end filters**, not database constraints. They do not rewrite records, automatically clear selections, or reject saves, imports or API assignments. Odoo's own permissions, company checks and other installed modules' validations still apply.

## Install

| Add-on | Purpose |
| --- | --- |
| `kpability_dependent_dropdown_filters` | Generic configuration and standard dropdown filtering; requires only Base and Web |
| `kpability_dependent_dropdown_crm_contacts` | Optional Customer Company and Primary Contact fields |
| `kpability_dependent_dropdown_hr` | Optional compatibility with existing department filters; requires HR |

Installation creates no active rules or business assignments. Upgrade all installed dropdown add-ons together.

## Set up a rule

As an administrator, enable developer mode and open **Settings → Technical → Dependent Dropdown Filters**.

1. Enter a **Name** and choose the Odoo **Company**.
2. Choose the **Model**, then the **Field**. The field picker lists that model's Many2one and Selection fields, including read-only fields.
3. Under **When**, pick a field, comparison and value, just like Stage Rules. Leave it empty to apply to every record in this company. No code editor is shown, even in developer mode.
4. Under **Show These Choices**, use the same visual conditions for a Many2one, or select the allowed values for a Selection.
5. For linked dropdowns, expand **Link to another dropdown (optional)**. Choose the choice's field and the matching field on this record. Every row must match.
6. Activate and save. Reopen the business form.

Multiple applicable rules for a field are combined: a choice must satisfy all of them, along with Odoo's existing domain. Different fields can form chains, such as Country → State → City, where the installed models provide those relationships. Changing a parent refreshes choices but never silently clears a child.

**When** supports fields directly on the current record; use **Link to another dropdown** for relationships. An empty parent offers no choices. A Selection rule with no selected values offers no choices.

## Examples

### CRM: companies only

- **Model:** Lead (`crm.lead`, including opportunities)
- **Field:** Customer Company (`customer_company_id`)
- **Show These Choices:** Is a Company is set; Active is set.

### CRM: Customer Company → Contact

- **Model:** Lead; **Field:** Contact (`partner_id`).
- **Show These Choices:** Is a Company is not set; Active is set.
- **Link to another dropdown:** Choice's Field **Related Company** (`parent_id`) matches this record's **Customer Company**.

These are two separately editable rules—not hard-coded bindings.

### Salesperson: Sales users only

- Choose **Salesperson** (`user_id`) on CRM or Contacts.
- **Show These Choices:** Active is set; Share User is not set.
- **Users With Access:** select the basic **Sales / User** group.

Users with that role are offered, including managers who inherit it. This filters the choices; it does not hide the Salesperson field or require an employee record. HR is not needed.

### Selection choices

Choose a Selection field, select its allowed values, and optionally add **When** conditions. The original choice labels and stored value remain intact.

## Warnings and limits

A selected value that no longer matches stays visible with:

> This selection is no longer available. Clear it or choose another.

This is guidance, not a save restriction. Native required fields and other Odoo validations are unaffected.

- Standard Many2one dropdowns, Search More, Selection menus, radio choices, badges and status bars use the applicable filters. Non-dropdown widgets (such as priority stars) and custom widgets that implement their own choices need integration.
- Rules follow the record's company, or the current company for models without one.
- No ACL, record rule or field access is bypassed. Inaccessible filter fields fail closed.
- Configuration and membership changes take effect when the business form is reopened.
- Existing fixed-binding rules are converted to editable model/field configurations on upgrade. Legacy department rules keep their department restriction.

See the [technical guide](docs/dynamic-dropdowns.md). The [original implementation record](docs/dependent-dropdown-filters.md) describes version 1 and is retained as historical evidence.
