# Kpability Pipeline Categories

Reusable category records and category-aware CRM pipelines for **Odoo 20
Enterprise**. The add-on depends on native `crm`; Enterprise validation uses
`web_enterprise` and `crm_enterprise` installed alongside it. No Studio, custom
role system, or frontend patch is required.

Website and incoming-email integrations are **deferred** to a separate PR;
see [issue #6](https://github.com/Kpability/kpability-workspace-management/issues/6).
This delivery provides core CRM pipeline categories only.

## Install and configure

1. Include this repository root in the server's add-on path, alongside the
   matching Odoo 20 server and Enterprise add-ons.
2. Install `kpability_pipeline_categories`. Do not install the retired website
   compatibility module on new deployments.
3. As a Settings administrator, open **CRM → Configuration → Settings**, enable
   **Pipeline Categories**, and save. Fresh installations start disabled;
   upgrading an older installation keeps navigation enabled unless a saved
   administrator choice already exists.
4. As a Sales Manager, open **CRM → Configuration → Pipeline → Pipeline
   Categories**.
5. Create a category and select existing CRM stages. Leave **Company** empty for a
   shared category, or select its owning company. Include a compatible **Won**
   stage if the native Won action is needed.
6. Save, then open **Sales → [category name]** or select **Open Pipeline**.
   The category's board limits its records and stage columns and supplies the
   category when creating a card.
7. Use **Reorder Stages** to arrange the pipeline stages with the native sequence
   handle. Stage order is native/global: a stage reused by several pipelines is
   reordered in every pipeline that uses it. Sales teams, Won/Lost and Folded
   remain native CRM behavior; they are intentionally not edited from the
   simplified category stage list.

CRM opens **All Opportunities**, not the first category. Named category links
appear directly under **Sales** and refresh in the editing browser after a
category is saved, renamed, archived, restored or deleted. Other open browsers
should reload after configuration or membership changes.

The **Sales → Pipelines** card overview remains a secondary route. Opening a card
shows only that pipeline's records and stages. **All Opportunities** remains
available even when the setting is off. **Uncategorized**, the card overview and
category configuration are shown when it is on. Turning it off hides navigation
only: categories, stage/team mappings, record classification and validation remain.
A minimal shared **General Sales** starter pipeline is created on installation; it does not
backfill existing CRM records.

Without a team adapter, direct links include active readable categories in the
selected companies, plus shared categories. With
`kpability_sales_team_pipeline_categories`, salespeople's direct links are the
union of categories mapped to active teams they belong to or lead. Sales
Managers do not need team membership, but company rules still apply. Menu
visibility does not grant CRM record access or replace assignment validation.
See [navigation solution and verification](docs/pipeline-category-navigation.md)
for issue #13, upgrade behavior and screenshots.

## Record behavior

- A lead/opportunity has at most one category. It is optional: existing records
  are not backfilled, and uncategorized CRM behavior remains native. The field is
  labeled **Category** in CRM; its technical name remains `pipeline_category_id`.
- A category with no mapped stage does **not** mean every stage is available.
- **Sales → Pipelines** is the category overview. Ordinary search filters still
  restrict records, not category-specific empty columns; use **Open Pipeline** for
  the scoped board.
- Category changes do not silently replace an existing stage. Choose a
  compatible stage explicitly, or clear the category, before saving.
- Shared categories apply across companies without granting access to their
  opportunities. Company-specific categories require a matching record company;
  companyless records can only use shared categories.
- Sales users can read permitted categories. Native Sales Managers configure
  them, including shared configuration with cross-company effect.
- Archived categories remain readable on existing records but cannot be newly
  assigned. Unrelated edits to those records remain possible.
- Names are Unicode-normalized, whitespace-normalized and case-insensitive for
  uniqueness within each company/shared scope. Archived names remain reserved.
- Used categories cannot be deleted. Removing a used mapping or narrowing its
  company/team scope is blocked even for archived or otherwise hidden records.
  Explicitly reclassify affected records before changing configuration. Errors
  do not disclose hidden records.
- Native Won/Lost is retained. Bulk Won chooses an eligible Won stage for each
  category/team; a missing compatible Won stage blocks the action. Merge requires
  matching classification, including categorized versus uncategorized records.

## Consumer contract

The standalone model is `crm.pipeline.category`; CRM classification is
`crm.lead.pipeline_category_id`. Mappings are `category.stage_ids`, with
`crm.stage.pipeline_category_ids` as a read-only inverse.

`category._check_assignable()` is the common read-access/active-category check.
Optional consumers must further narrow eligibility without broadening native
stage or record access. The base add-on does not depend on team/category mapping,
stage rules, dropdown engines, reason dialogs or `workspace_management`.

## Validation and release

### Upgrading an installation from PR #4

Back up the matching database, filestore and code first. Upgrade
`kpability_pipeline_categories` **and**, if already installed,
`kpability_website_pipeline_categories`; do not delete/uninstall the latter as
part of this update. The small compatibility layer retains existing mappings
and template references without offering the integration.

The base migration disables only native mail aliases owned by the retired
pipeline-email configuration. Exact previous native alias names are retained in
`s_deferred_alias_name`; original configuration and CRM records are not deleted.
Ordinary native CRM email aliases and website forms remain native and available.
Do not manually reactivate retired aliases before a separately reviewed follow-up.

The category has no email or website tabs. The website category endpoint and
editor block are removed; old template references display an unavailable notice.
Previously copied forms are disabled in the browser, and cached pipeline-specific
submissions are rejected by the server without creating CRM records.

### Tests

Run the Odoo transaction suite with:

```bash
python /path/to/odoo/odoo-bin \
  --addons-path=/path/to/enterprise,/path/to/odoo/addons,/path/to/this/repository \
  --database=your_disposable_test_database \
  --update=kpability_pipeline_categories \
  --test-enable \
  --test-tags=/kpability_pipeline_categories \
  --stop-after-init
```

Supply database connection settings separately. Fresh-install validation must
also install `web_enterprise,crm_enterprise` to exercise the intended edition.
For installed-website upgrade regression, include both module names in
`--update` and both module tags in `--test-tags`.
See [implementation and verification](docs/pipeline-categories.md)
for the actual tested revisions, results, local setup and outstanding checks.
Module-specific documentation and screenshots live in `docs/`; the Odoo
transaction suite lives in `tests/`. The issue #13 guide records the separate
local browser checks and their scope.

Do not infer categories from historical names or overwrite legacy data. Take a
matching database/filestore/code backup before rollout; rollback is not merely a
code checkout. Odoo.sh integration, optional-module regression and independent
checker approval are separate release gates; local success is not production
certification.
