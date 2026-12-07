# Pipeline Categories: Settings and direct Sales menus

Solution for [issue #13](https://github.com/Kpability/kpability-workspace-management/issues/13).
Implemented locally on `fix/pipeline-category-navigation`, based on merged
branch `20` at `367f383`. This is not a production deployment or approval record.

## Agreed behavior

| Situation | Result |
| --- | --- |
| Fresh installation | Pipeline Categories navigation starts **off**. A Settings administrator enables it. |
| Upgrade from an older installed version | Navigation stays available: the migration enables it if no saved choice exists. An explicit saved off/on choice is preserved. |
| Open CRM | **All Opportunities** opens first, not an arbitrary category. Native filters such as **My Opportunities** still apply. |
| Enable the setting | Category configuration, the secondary **Pipelines** overview, **Uncategorized**, and eligible named category links are available. |
| Disable the setting | Those navigation entries disappear. Categories, stage/team mappings, existing CRM classifications and validation remain intact. **All Opportunities** stays available. |
| Save or rename a category | Its named Sales menu is created or updated, without duplicate entries. The editing browser refreshes its menu. |
| Archive / restore / delete | The corresponding menu disappears / returns / is removed. Existing protection against deleting a used category still applies. |

This is a navigation switch, not an uninstall button, access-control switch,
or suspension of existing category validation. The Category field and existing
classification remain in CRM.

## 1. Enable the feature

**Who:** a Settings administrator.

1. Open **CRM → Configuration → Settings**.
2. Tick **Pipeline Categories** — circle **1** below.
3. Press **Save** — circle **2**.

![CRM Settings with the Pipeline Categories checkbox and Save button circled](evidence/navigation/01-settings-annotated.png)

To turn navigation off, untick the same checkbox and save. Other open browser
sessions should reload after settings changes.

## 2. Configure the categories

**Who:** a Sales Manager.

1. With the setting enabled, open
   **CRM → Configuration → Pipeline → Pipeline Categories**.
2. Create or edit a category. Enter its name and select existing stages.
3. Choose its **Company**, or leave Company empty for a shared category.
4. If the Sales Team Pipeline Categories adapter is installed, map the category
   to the appropriate sales teams. Existing team/company compatibility checks
   still apply.
5. Save. Its name becomes a direct Sales menu entry for eligible users.

A category needs at least one mapped stage before its pipeline can open.
Map a compatible Won stage if the native Won action is needed.

## 3. Open a named pipeline

**Who:** a Sales user.

1. Press the circled **Sales** menu.
2. Select a category directly, for example **New Business** — circle **1** —
   or **Renewals** — circle **2**.
3. Use **All Opportunities** to return to the unscoped CRM view.

![Sales dropdown with Sales, New Business and Renewals circled](evidence/navigation/02-sales-menus-annotated.png)

The example salesperson belongs to two teams, so both corresponding category
links appear. Internal Projects is not mapped to either of their teams and is
not offered as a direct link.

### Which links appear?

- **Core module only:** active readable categories in the selected companies,
  including shared categories.
- **With the team adapter:** salespeople see the union of categories mapped to
  active teams they belong to **or lead**, not just their default team.
- **Sales Managers:** no team membership is required; selected-company and
  category access restrictions still apply.
- Archived categories are not offered as new direct links.

This filtering applies to the **direct named menu links**. It does not redefine
the existing category overview or category record permissions. Hiding a link
does not revoke record access; showing it does not grant access to opportunities.

Reload after another browser changes configuration, team membership or team
mappings. There is no cross-session live push.

## 4. Work in the scoped board

![New Business board with its category, example opportunity and New button circled](evidence/navigation/03-category-board-annotated.png)

1. **Category:** the example card is classified as New Business.
2. **Opportunity:** only matching opportunities are shown; the example renewal
   is not on this board. Only this category's eligible mapped stage columns appear.
3. **New:** create a card with the category supplied by this pipeline. Native
   access, company, stage and team-assignment checks still apply.

Native filters remain active. If a board looks empty, check **My Opportunities**
and other filters as well as company selection and access rights.

## Implementation notes

- Core version: `20.0.1.3.0`; team adapter: `20.0.1.1.0`.
- The native `res.config.settings` checkbox persists
  `kpability_pipeline_categories.navigation_enabled`.
- Each category owns one generated native menu and server action. Category
  create/write/archive/delete synchronizes only that owned metadata.
- The generated action contains a fixed call with an integer category ID.
  It rechecks the setting and the caller's eligibility, then reuses
  `action_open_pipeline()`. Business access is not elevated.
- Menu filtering runs after the native menu cache on a copy of its result.
  It rechecks company selection and memberships on each menu load, avoiding
  cached visibility leaking between users or companies. The HTTP menu route's
  selected-company cookie is validated against the user's allowed companies;
  explicit RPC company context takes precedence.
- A small native web service reloads menus after successful category edit RPCs.
  No global controller patch or custom menu widget is introduced.
- The upgrade backfills menu/action metadata, including inactive categories,
  without reclassifying CRM records or changing stage/team mappings.
- Uninstall cleans up generated menu/action metadata.

## Local verification

Validated on Odoo 20 with `web_enterprise` and `crm_enterprise`, disposable
PostgreSQL databases, and Chromium. Screenshots use synthetic demonstration
records, not customer data.

| Check | Result |
| --- | --- |
| Core + team adapter transaction regression | **92 tests, 0 failures, 0 errors** |
| Standalone core transaction regression, without the team adapter | **51 tests, 0 failures, 0 errors** |
| Upgrade from merged `367f383`, no existing setting | Enabled; category business fields, stage/team mappings and CRM records preserved |
| Upgrade with an explicit disabled setting | Stayed disabled; the same business-data snapshot preserved |
| Upgrade metadata backfill | One menu/action per category, including the archived fixture; three categories checked |
| Uninstall on a separate database clone | Both modules uninstalled; all three generated menus and actions removed |
| Browser: Settings checkbox/save, off/on round trip | Passed; hiding navigation did not delete the two example opportunities |
| Browser: category create and rename using the native form | Passed; Sales menus refreshed without a page reload |
| Browser: archive, restore and delete through native ORM RPCs | Passed; the same menu-refresh service handled each response |
| Browser: initial CRM entry, two-team links, two distinct scoped boards | Passed |
| Browser: native HTTP menu reload for company A → B → A | Passed; company-specific links changed and the shared link stayed available |
| Browser JavaScript errors during the workflow | None |
| Settings and Sales menu at 1440×960 and 1280×720 | Checked |

The transaction tests cover Settings/metadata permissions, metadata idempotence,
stale links, company A/B/A switching, HTTP-cookie validation, membership changes,
leadership, archived teams, manager visibility and unchanged assignment checks.
The menu-only security boundary is intentional.

To rerun the combined transaction suite against a disposable database with the
two modules installed:

```bash
python /path/to/odoo/odoo-bin \
  --addons-path=/path/to/enterprise,/path/to/odoo/addons,/path/to/this/repository \
  --database=your_disposable_test_database \
  --update=kpability_pipeline_categories,kpability_sales_team_pipeline_categories \
  --test-enable \
  --test-tags=/kpability_pipeline_categories,/kpability_sales_team_pipeline_categories \
  --stop-after-init
```

Supply database connection settings separately. For a fresh-install test, use
`--init=web_enterprise,crm_enterprise,kpability_pipeline_categories,kpability_sales_team_pipeline_categories`
instead of `--update`.

Before rollout, back up matching code, database and filestore; upgrade both
installed modules and test in staging. The historical
[core implementation record](pipeline-categories.md) is separate evidence, not
verification of this change. Other optional modules, hosted staging, production
and independent reviewer approval remain separate release gates.
