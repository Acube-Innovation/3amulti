app_name = "a3_3a_trading"
app_title = "A3 3A Trading"
app_publisher = "A3 3A Trading"
app_description = "Custom app for A3 3A Trading"
app_email = "admin@example.com"
app_license = "mit"

# Apps
# ------------------

required_apps = ["erpnext"]

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "a3_3a_trading",
# 		"logo": "/assets/a3_3a_trading/logo.png",
# 		"title": "A3 3A Trading",
# 		"route": "/a3_3a_trading",
# 		"has_permission": "a3_3a_trading.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `a3_3a_trading/dock/a3_3a_trading/a3_3a_trading.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/a3_3a_trading/css/a3_3a_trading.css"
# app_include_js = "/assets/a3_3a_trading/js/a3_3a_trading.js"

# include js, css files in header of web template
# web_include_css = "/assets/a3_3a_trading/css/a3_3a_trading.css"
# web_include_js = "/assets/a3_3a_trading/js/a3_3a_trading.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "a3_3a_trading/public/scss/website"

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
# app_include_icons = "a3_3a_trading/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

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
# 	"methods": "a3_3a_trading.utils.jinja_methods",
# 	"filters": "a3_3a_trading.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "a3_3a_trading.install.before_install"
# after_install = "a3_3a_trading.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "a3_3a_trading.uninstall.before_uninstall"
# after_uninstall = "a3_3a_trading.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "a3_3a_trading.utils.before_app_install"
# after_app_install = "a3_3a_trading.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "a3_3a_trading.utils.before_app_uninstall"
# after_app_uninstall = "a3_3a_trading.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "a3_3a_trading.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "a3_3a_trading.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "a3_3a_trading.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["a3_3a_trading.search.awesomebar_results"]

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
# 		"a3_3a_trading.tasks.all"
# 	],
# 	"daily": [
# 		"a3_3a_trading.tasks.daily"
# 	],
# 	"hourly": [
# 		"a3_3a_trading.tasks.hourly"
# 	],
# 	"weekly": [
# 		"a3_3a_trading.tasks.weekly"
# 	],
# 	"monthly": [
# 		"a3_3a_trading.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "a3_3a_trading.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "a3_3a_trading.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "a3_3a_trading.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "a3_3a_trading.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["a3_3a_trading.utils.before_request"]
# after_request = ["a3_3a_trading.utils.after_request"]

# Job Events
# ----------
# before_job = ["a3_3a_trading.utils.before_job"]
# after_job = ["a3_3a_trading.utils.after_job"]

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
# 	"a3_3a_trading.auth.validate"
# ]

# on_social_login = "a3_3a_trading.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []



doc_events = {
	"Item": {
		"before_insert": "a3_3a_trading.item_code.before_insert",
		"after_insert": "a3_3a_trading.item_code.after_insert",
		"after_delete": "a3_3a_trading.item_code.after_delete",
	},
}

doctype_js = {"Item": "public/js/item.js"}

_restricted = ["Customer", "Quotation", "Sales Order", "Sales Invoice"]
permission_query_conditions = {dt: "a3_3a_trading.permissions.query_conditions" for dt in _restricted}
has_permission = {dt: "a3_3a_trading.permissions.has_permission" for dt in _restricted}

after_install = "a3_3a_trading.setup.install.after_install"
after_migrate = "a3_3a_trading.setup.install.after_migrate"
