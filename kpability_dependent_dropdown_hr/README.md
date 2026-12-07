# Optional department / salesperson adapter

Requires **HR** and the **CRM and Contacts** adapter. It adds department → salesperson filtering to the native CRM and Contacts Salesperson fields. Installing it creates no filters, departments, employees, or assignments.

Existing department rules are retained on upgrade: choices are active internal users linked to an active public employee in the configured exact department and company. A department named "Sales" is not a role lookup, and sub-departments are not included.

Missing configuration or access never broadens the list. Native access rules still apply, and no private HR access is granted.

For new rules, use the generic Model → Field configuration and visual conditions. To offer only users with a Sales role, choose **Required Access → Sales / User**; HR is not required. Rules are display-only and do not reject saves, imports or API assignments. See the [core guide](../kpability_dependent_dropdown_filters/README.md).
