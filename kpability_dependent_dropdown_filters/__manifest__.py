{
    "name": "Kpability Dependent Dropdown Filters",
    "summary": "Configure dynamic dropdown choices and relationships from the user interface",
    "version": "20.0.2.0.0",
    "category": "Technical",
    "author": "Kpability",
    "license": "LGPL-3",
    "depends": ["base", "web"],
    "data": [
        "security/ir.access.csv",
        "views/dropdown_filter_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "kpability_dependent_dropdown_filters/static/src/**/*",
        ],
        "web.assets_unit_tests": [
            "kpability_dependent_dropdown_filters/static/tests/**/*.test.js",
        ],
    },
    "installable": True,
    "application": False,
}
