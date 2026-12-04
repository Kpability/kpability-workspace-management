# CRM and Contacts dependent dropdowns

Adds **Customer Company** in CRM and **Primary Contact** on Contacts company forms. No native field is renamed, inferred, or backfilled.

The core add-on now filters any supported model's Many2one or Selection fields. This companion is needed only for these extra fields, not for generic filtering or Sales-role filtering. Installing it creates **no active rules**.

Configure model/field rules in **Settings → Technical → Dependent Dropdown Filters**.

- **CRM:** Customer Company → Contact (leads and opportunities)
- **Contacts:** Company → Primary Contact (Sales & Purchase, on saved companies)

Use Available Records and Depends On to choose the restrictions. The filters guide choices on screen; they do not reject saves or imports. See the [core guide](../kpability_dependent_dropdown_filters/README.md) for complete examples.
