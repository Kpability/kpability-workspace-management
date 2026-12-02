# Dependent Dropdown Filters

**Choose the parent first, then pick only from the records that belong to it.**

Example: choose **Acme** as the Customer Company and the Contact dropdown offers only Acme's people. Choose **Brightline** and it offers only Brightline's people. Less scrolling, fewer mismatched pairs.

## What it filters

| Where | Choose first | Then the dropdown offers |
| --- | --- | --- |
| CRM lead or opportunity | Customer Company | Active people linked directly to that company |
| Contacts company form | The saved company | That company's Primary Contact |
| CRM or Contacts (optional HR) | Department | Active salespeople in that exact department |

The CRM and Contacts bindings come with the CRM and Contacts adapter. Department filtering is optional and needs the HR adapter.

## Install

| Add-on | What it adds |
| --- | --- |
| `kpability_dependent_dropdown_filters` | Configuration screen and filtering engine |
| `kpability_dependent_dropdown_crm_contacts` | CRM Customer Company → Contact and Contacts Primary Contact |
| `kpability_dependent_dropdown_hr` (optional) | Department → Salesperson for CRM and Contacts; requires HR |

Installing does **not** activate a filter, change existing records, or create mappings. New rules start inactive.

## Set up a rule

1. Turn on developer mode: **Settings → General Settings → Developer Tools → Activate the developer mode**.
2. Open **Settings → Technical → Dependent Dropdown Filters**.
3. Click **New**.
4. Enter a **Name**, for example `CRM Contact Filter`.
5. Choose the **Company** — the Odoo company where the rule applies. This is not the customer company on the opportunity.
6. Choose the **Supported Binding**, for example `CRM: Customer Company → Contact`.
7. Tick **Active**.
8. Click the cloud icon (**Save manually**).

Notes:

- Use one rule per company and binding. An inactive (archived) rule still counts as the maintained rule for that pair.
- For a department binding, choose the exact department in the same Odoo company. Sub-departments are not included, and the department name is not used as a match.
- Review existing assignments and access before activating a rule on a live database.

## Use it

**CRM**

1. Open an opportunity: **CRM → Sales → My Pipeline**.
2. Choose **Customer Company**.
3. Open **Contact** and pick one of the offered people.
4. Click **Save manually**.

**Contacts**

1. Open a saved company.
2. Open **Sales & Purchase → Primary Contact**.
3. Pick one of the offered people.
4. Click **Save manually**.

The company must be saved before the Contacts selector can be used.

## When the parent changes

If you change the Customer Company, the old contact stays on the form with a warning. Clear it or choose a matching record before saving. **Discard** returns to the last saved pair.

Unrelated edits are still allowed. Existing records are not rewritten when a rule, contact hierarchy, or department changes.

## Good to know

- The filter guides new selections. It does not backfill or clean up existing data.
- Only active, directly linked people are offered. Grandchildren and archived records are excluded.
- Native access rules still apply. The filter is not a security or roles replacement.
- Supported today: CRM and Contacts, plus the optional HR department bindings. Other modules need their own adapter.
- Reopen a form after changing configuration or membership.

## More detail

- [Implementation record and test evidence](docs/dependent-dropdown-filters.md)
- [Screenshots and results](docs/evidence/README.md)
- [Development plan](../docs/development/dependent-dropdown-filters.md)
