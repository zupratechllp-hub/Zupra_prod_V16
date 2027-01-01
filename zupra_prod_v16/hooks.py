app_name = "zupra_prod_v16"
app_title = "Zupra Prod V16"
app_publisher = "Zupra Tech LLP"
app_description = "Zupra production customizations for Frappe v16"
app_email = "pavanshinde52905@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "zupra_prod_v16",
# 		"logo": "/assets/zupra_prod_v16/logo.png",
# 		"title": "Zupra Prod V16",
# 		"route": "/zupra_prod_v16",
# 		"has_permission": "zupra_prod_v16.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `zupra_prod_v16/dock/zupra_prod_v16/zupra_prod_v16.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
app_include_css = "/assets/zupra_prod_v16/css/zupra_prod_v16.css?v=20261120.2"
app_include_js = "/assets/zupra_prod_v16/js/zupra_branding.js?v=20261027.7"

# include js, css files in header of web template
web_include_css = [
	"/assets/zupra_prod_v16/css/zupra_prod_v16.css?v=20261027.7",
	"/assets/zupra_prod_v16/css/zupra_login.css?v=20261022.4",
]
web_include_js = "/assets/zupra_prod_v16/js/zupra_login.js?v=20261022.2"
update_website_context = ["zupra_prod_v16.branding.update_website_context"]
boot_session = "zupra_prod_v16.branding.boot_session"
# web_include_js = "/assets/zupra_prod_v16/js/zupra_prod_v16.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "zupra_prod_v16/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "zupra_prod_v16/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
home_page = "desk/erpnext"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "zupra_prod_v16.utils.jinja_methods",
# 	"filters": "zupra_prod_v16.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "zupra_prod_v16.install.before_install"
# after_install = "zupra_prod_v16.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "zupra_prod_v16.uninstall.before_uninstall"
# after_uninstall = "zupra_prod_v16.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "zupra_prod_v16.utils.before_app_install"
# after_app_install = "zupra_prod_v16.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "zupra_prod_v16.utils.before_app_uninstall"
# after_app_uninstall = "zupra_prod_v16.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "zupra_prod_v16.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "zupra_prod_v16.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["zupra_prod_v16.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"zupra_prod_v16.tasks.all"
# 	],
# 	"daily": [
# 		"zupra_prod_v16.tasks.daily"
# 	],
# 	"hourly": [
# 		"zupra_prod_v16.tasks.hourly"
# 	],
# 	"weekly": [
# 		"zupra_prod_v16.tasks.weekly"
# 	],
# 	"monthly": [
# 		"zupra_prod_v16.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "zupra_prod_v16.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "zupra_prod_v16.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "zupra_prod_v16.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "zupra_prod_v16.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
before_request = ["zupra_prod_v16.branding.redirect_desk_root"]
# after_request = ["zupra_prod_v16.utils.after_request"]

# Job Events
# ----------
# before_job = ["zupra_prod_v16.utils.before_job"]
# after_job = ["zupra_prod_v16.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"zupra_prod_v16.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


# Ask Zupra chatbot
_az = globals().get("app_include_js", [])
if isinstance(_az, str):
    _az = [_az]
app_include_js = list(_az) + ["/assets/zupra_prod_v16/js/ask_zupra.js?v=20261120.1"]

# Zupra UI restyle
_zc = globals().get("app_include_css", [])
if isinstance(_zc, str):
    _zc = [_zc]
app_include_css = list(_zc) + ["/assets/zupra_prod_v16/css/zupra_ui.css?v=2"]

_zj = globals().get("app_include_js", [])
if isinstance(_zj, str):
    _zj = [_zj]
app_include_js = list(_zj) + ["/assets/zupra_prod_v16/js/zupra_ui.js?v=20261117.1"]

# Zupra UI restyle - Round 2
_zc2 = globals().get("app_include_css", [])
if isinstance(_zc2, str):
    _zc2 = [_zc2]
app_include_css = list(_zc2) + ["/assets/zupra_prod_v16/css/zupra_ui2.css?v=2"]

_zj2 = globals().get("app_include_js", [])
if isinstance(_zj2, str):
    _zj2 = [_zj2]
app_include_js = list(_zj2) + ["/assets/zupra_prod_v16/js/zupra_ui2.js?v=2"]

# Zupra UI restyle - Round 3
_zc3 = globals().get("app_include_css", [])
if isinstance(_zc3, str):
    _zc3 = [_zc3]
app_include_css = list(_zc3) + ["/assets/zupra_prod_v16/css/zupra_ui3.css?v=6"]

_zj3 = globals().get("app_include_js", [])
if isinstance(_zj3, str):
    _zj3 = [_zj3]
app_include_js = list(_zj3) + ["/assets/zupra_prod_v16/js/zupra_ui3.js?v=20261117.1"]

# Zupra UI restyle - Round 4
app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_ui4.css?v=35"]
app_include_js = list(app_include_js) + ["/assets/zupra_prod_v16/js/zupra_ui4.js?v=4"]

# Zupra UI restyle - Round 7
app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_ui5.css?v=1"]
app_include_js = list(app_include_js) + ["/assets/zupra_prod_v16/js/zupra_ui5.js?v=1"]

# Zupra UI restyle - Round 8
app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_ui6.css?v=2"]
app_include_js = list(app_include_js) + ["/assets/zupra_prod_v16/js/zupra_ui6.js?v=1"]

# Zupra UI restyle - Round 9
app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_ui7.css?v=20261117.1"]
app_include_js = list(app_include_js) + ["/assets/zupra_prod_v16/js/zupra_ui7.js?v=20261117.1"]

# Zupra UI restyle - Round 10 (top navigation)
app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_ui8.css?v=9"]
app_include_js = list(app_include_js) + ["/assets/zupra_prod_v16/js/zupra_ui8.js?v=1798632464"]

# Zupra UI restyle - Round 11 (sidebar icons, top bar polish)
app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_ui9.css?v=1793948586"]
app_include_js = list(app_include_js) + ["/assets/zupra_prod_v16/js/zupra_ui9.js?v=10"]


# Zupra Dark Theme overrides (must come last so it wins specificity battles)
app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_dark.css?v=20"]
app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_dark.css?v=21"]

# Zupra Typography Refactoring (Modern Web-App Standards: Linear/Stripe/Vercel density)
app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_typography.css?v=13"]
app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_ui10.css?v=2"]

app_include_css = list(app_include_css) + ["/assets/zupra_prod_v16/css/zupra_ui11.css?v=20261120.6"]

# ZU navbar fix
app_include_js = (lambda v: ([v] if isinstance(v, str) else list(v)))(globals().get("app_include_js", [])) + ["/assets/zupra_prod_v16/js/zu_navbar_fix.js?v=2"]

# BOM level column
doctype_js = {"BOM": "public/js/bom_level.js"}
after_migrate = ["zupra_prod_v16.bom_level.create_level_field"]
after_migrate.append("zupra_prod_v16.bom_plant.create_plant_field")
