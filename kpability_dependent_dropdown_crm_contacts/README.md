# CRM and Contacts dependent dropdowns

Adds the approved **Customer Company** field in CRM and the **Primary Contact** field on Contacts company forms. No native field is renamed, inferred, or backfilled.

Install this add-on for company → contact filtering without HR. It adds two supported bindings to the configuration screen but creates **no active rules**.

Configure one rule per Odoo company and binding in **Settings → Technical → Dependent Dropdown Filters**.

- **CRM:** Customer Company → Contact (leads and opportunities)
- **Contacts:** Company → Primary Contact (Sales & Purchase, on saved companies)

Only active, direct-child individuals are offered when the rule is active. See the [core guide](../kpability_dependent_dropdown_filters/README.md) for setup and behavior.
