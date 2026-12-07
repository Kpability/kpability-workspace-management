# Dynamic dropdowns — version 20.0.2.0.0

This replaces the version 1 fixed-binding and ORM-validation design, following the December 4 review. Configuration remains stored in Odoo; business assignments are not constrained by this add-on.

## Configuration

`dropdown.filters` selects `ir.model` and an `ir.model.fields` Many2one or Selection. **When → Show These Choices** uses native visual field/comparison/value controls, like Stage Rules. The scoped `dropdown_condition` widget never enables the code editor, including in developer mode. It stores literal domains, never evaluated Python. Selection choices come from the actual field definition, including callable selections. Linked fields are available under an optional expandable section.

`dropdown.filter.dependency` connects a source field on the current record to a compatible field on a candidate. Many2one links compare IDs; a compatible Many2many candidate uses membership. A saved record's ID can link to a foreign key, e.g. a company's Primary Contact. Multiple relationships and matching rules intersect.

Only administrators manage configuration. Internal users can read company-scoped rule metadata; they receive no additional access to model metadata, business records, groups or HR records.

## View and widget integration

`base.get_view` adds readable dependency fields to the individual response, after native access postprocessing. No permanent inherited business views are generated and cached architectures are not mutated. `get_views` includes rules in the selected field's metadata. Stored configuration names avoid requiring ordinary users to read `ir.model` or `ir.model.fields`.

The frontend combines each active rule with the native widget domain, using the current record company, condition values and parent values. It does not replace native widgets, contexts, search pagination, ACLs or record rules. Standard Selection widgets filter option copies; the original field definition and saved value are not modified. A stale selection remains visible with a short warning.

Many2one eligibility warnings use normal, access-controlled searches. Stale async responses are ignored. Request failures do not block editing or saving. Standard dropdown, Selection, radio, badge and status-bar widgets are integrated; bespoke widgets with independent searches are outside this integration.

Conditions on the current record use direct fields. Candidate domains may traverse readable relations. Unreadable fields produce a closed choice set without exposing their values. Empty parent values produce no choices.

## Save behavior and upgrade

There are no dropdown create/write checks, onchange clearing, import restrictions, context bypasses or data repairs. Existing mixin/computed-field names remain for upgrade compatibility but are no longer business-form domains. Other modules' native validations remain authoritative.

Upgrade all installed dropdown add-ons. The end migration runs after companion modules are loaded and converts old binding configurations to model/field/dependency settings; legacy HR configurations retain exact-department/public-employee eligibility. This changes configuration only, never assignments or their audit fields.

The automated suite covers generic fields without companion modules, selection values, model/type validation, relationship compatibility, role inheritance, company/access boundaries, uncached view metadata, unchanged business audit fields and absence of save-time filtering. Frontend tests cover native-domain intersection, reactive parent changes, missing parents, multiple rules and selections without data mutation.

## Local verification

Verified against the local Odoo 20 Community and Enterprise checkouts:

| Check | Result |
| --- | --- |
| All 12 repository add-ons, fresh install | 144 checks, no failures or errors |
| All 12 repository add-ons, upgrade | 142 checks, no failures or errors |
| Core only, without CRM/HR companions | 19 checks, no failures or errors |
| Version 1 presentation database clone, upgrade | 31 checks, no failures or errors; lead and partner assignments/audit fields unchanged |
| Native HOOT frontend runner | 11 tests, 30 assertions passed; includes visual condition editing with no code editor in developer mode |
| Browser business workflow | Parent-dependent contact choices, short warning, non-blocking save and Sales-role choices passed |

Evidence is local under `/tmp/opencode/kpability-ddf-dynamic/`; it is not an Odoo.sh build result.
