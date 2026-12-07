# Sales Team Pipeline Categories

**Limit each sales team to the pipeline categories it should use.**

When a lead or opportunity belongs to a sales team, the **Category** field offers only the categories mapped to that team. This keeps ownership clear and prevents a team from using a category it does not handle.

Example:

- **Direct Sales** can use **New Business** and **Renewal**.
- **Partner Sales** can use **Partner**.

A Direct Sales opportunity offers New Business and Renewal. A Partner Sales opportunity offers only Partner.

## Install

Requires the **Pipeline Categories** add-on (`kpability_pipeline_categories`). Install `kpability_sales_team_pipeline_categories` after it.

Installation does not create mappings, assign categories, reset stages, or change existing records.
For category menus and configuration, a Settings administrator first enables
**Pipeline Categories** in **CRM → Configuration → Settings** and saves.

## Set up the mappings

As a **Sales Manager**:

1. Open **CRM → Configuration → Sales Teams**.
2. Open a sales team.
3. Open the **Pipeline Categories** tab.
4. Add the categories this team may use.
5. Save.

You can edit the same mapping from the category side:

1. Open **CRM → Configuration → Pipeline → Pipeline Categories**.
2. Open a category.
3. In **Sales Teams**, add or remove teams.
4. Save.

Both screens update the same relationship. Only Sales Managers can edit it; salespeople see it read-only.

### Company scope

- A **shared** category has no company and can be used by teams in any company.
- A company category can be used only by teams in that company.
- A team with a company can use shared categories and its own company's categories.
- A team without a company can use shared categories only.

New teams default to the active company. To create a shared-only team, clear **Company** in **Team Details** before adding categories. Existing teams keep their current company.

## Check compatibility before rollout

Open **CRM → Configuration → Pipeline → Pipeline Team Compatibility**.

This read-only report lists CRM records whose current team, category, company, or stage combination does not fit the configured mappings. It includes archived records. Use it to add missing mappings or reclassify records. It respects the reader's access and selected companies; an empty report for one restricted user is not global clearance. Run it for each relevant company and user group.

## Use it in CRM

When category navigation is enabled, **Sales → [category name]** opens that
category's existing scoped pipeline. Salespeople see the union of categories
mapped to active teams they belong to or lead; managers see active readable
categories across the selected companies without needing team membership.
CRM initially opens **All Opportunities**. Reload other open browsers after
membership or mapping changes. This navigation filtering is not a record
access rule; existing native permissions and assignment checks still apply.

1. Open a lead or opportunity.
2. Choose the **Sales Team**.
3. The **Category** field offers only that team's mapped categories.
4. Choose a category if needed and save.

Category remains optional. Native stages, Won/Lost, assignment, conversion, merge, and other CRM behavior still work normally.

If you change the team, the current category is not cleared automatically. If it does not fit the new team, Odoo blocks the save. Choose a compatible category or team, or clear the category. **Discard** restores the saved values.

Quick-create forms also show the **Sales Team** field, so you can choose the right team before saving.

## Good to know

- **No automatic mapping or backfill.** Installation and upgrades do not infer categories, choose defaults, reset stages, or rewrite existing records.
- **Missing team or empty mapping** means no new categorized assignments, not "all categories."
- **Used mappings are protected.** You cannot remove a mapping, narrow a team's company, or delete a used team while categorized history exists — including archived and Won/Lost records. Reclassify those records explicitly first.
- **Archived teams and categories** keep their history but cannot receive new categorized assignments.
- **Existing invalid combinations** are not repaired automatically. Unrelated edits remain possible; changing routing or stage requires a valid final combination.
- **Native access still applies.** This module does not grant category or record access.
- **Before go-live:** confirm the normal upgrade has retired the legacy website/email intake (for an existing database, do not uninstall the legacy companion), then smoke-test staging. This add-on does not migrate or disable those legacy routes itself.

## More detail

- [Implementation and verification record](docs/sales-team-pipeline-categories.md)
- [Screenshots and evidence](docs/evidence/README.md)
