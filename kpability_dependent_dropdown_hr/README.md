# Optional department / salesperson adapter

Requires **HR** and the **CRM and Contacts** adapter. It adds department → salesperson filtering to the native CRM and Contacts Salesperson fields. Installing it creates no filters, departments, employees, or assignments.

Choose an explicit department per Odoo company. A person is offered only when they are an active internal user linked to an active public employee in that exact department and company. A department named "Sales" is not a lookup rule, and sub-departments are not included.

Missing configuration or access never broadens the list. Native access rules still apply, and no private HR access is granted.

Configure in **Settings → Technical → Dependent Dropdown Filters**, then test with an ordinary salesperson before activating on a live database. See the [core guide](../kpability_dependent_dropdown_filters/README.md).
