import re

import frappe
from frappe import _
from frappe.utils import cint


def _ensure_logged_in():
	if frappe.session.user == "Guest":
		frappe.throw(_("Login required"), frappe.PermissionError)


def _company_abbr(company_name: str) -> str:
	parts = re.findall(r"[A-Za-z0-9]+", company_name or "")
	if not parts:
		return "CO"
	joined = "".join(parts).upper()
	return joined[:5] if len(joined) > 5 else joined


@frappe.whitelist()
def get_hub_data():
	_ensure_logged_in()

	user = frappe.session.user
	user_doc = frappe.get_cached_doc("User", user)
	user_roles = set(frappe.get_roles(user))

	companies = frappe.get_all(
		"Company",
		fields=["name", "abbr", "default_currency", "creation", "modified"],
		order_by="creation asc",
	)

	languages = frappe.get_all(
		"Language",
		filters={"enabled": 1},
		fields=["name", "language_code"],
		order_by="name asc",
	)

	return {
		"user": {
			"name": user_doc.full_name or user_doc.name,
			"email": user_doc.email,
			"language": user_doc.language or frappe.db.get_single_value("System Settings", "language"),
		},
		"ip": frappe.local.request_ip or "-",
		"languages": languages,
		"companies": companies,
		"can_create_company": frappe.has_permission("Company", "create"),
		"can_manage_2fa": "System Manager" in user_roles or user == "Administrator",
		"two_factor": {
			"enabled": cint(frappe.get_system_settings("enable_two_factor_auth")),
			"method": frappe.get_system_settings("two_factor_method") or "OTP App",
		},
	}


@frappe.whitelist()
def set_language(language: str):
	_ensure_logged_in()
	if not language:
		frappe.throw(_("Language is required"))

	if not frappe.db.exists("Language", {"language_code": language, "enabled": 1}):
		frappe.throw(_("Language is not available"))

	frappe.db.set_value("User", frappe.session.user, "language", language, update_modified=False)
	frappe.db.commit()
	frappe.clear_cache(user=frappe.session.user)
	return {"ok": True, "language": language}


@frappe.whitelist()
def set_2fa_method(method: str):
	_ensure_logged_in()

	role_set = set(frappe.get_roles(frappe.session.user))
	if "System Manager" not in role_set and frappe.session.user != "Administrator":
		frappe.throw(_("Only System Manager can change 2FA setup"), frappe.PermissionError)

	target_map = {
		"google": "OTP App",
		"otp app": "OTP App",
		"otp": "OTP App",
		"email": "Email",
	}
	target = target_map.get((method or "").strip().lower())
	if not target:
		frappe.throw(_("Invalid 2FA method"))

	frappe.db.set_single_value("System Settings", "enable_two_factor_auth", 1)
	frappe.db.set_single_value("System Settings", "two_factor_method", target)
	frappe.db.commit()
	frappe.clear_cache()

	return {"ok": True, "enabled": 1, "method": target}


@frappe.whitelist()
def create_company(company_name: str, industry: str | None = None):
	_ensure_logged_in()

	if not frappe.has_permission("Company", "create"):
		frappe.throw(_("You do not have permission to create Company"), frappe.PermissionError)

	company_name = (company_name or "").strip()
	if not company_name:
		frappe.throw(_("Company Name is required"))

	if frappe.db.exists("Company", company_name):
		frappe.throw(_("Company {0} already exists").format(company_name))

	meta = frappe.get_meta("Company")
	available_fields = {d.fieldname for d in meta.fields}

	payload = {
		"doctype": "Company",
		"company_name": company_name,
		"abbr": _company_abbr(company_name),
	}

	if "default_currency" in available_fields:
		payload["default_currency"] = (
			frappe.db.get_single_value("Global Defaults", "default_currency") or "IDR"
		)

	if "country" in available_fields:
		payload["country"] = frappe.db.get_single_value("Global Defaults", "country") or "Indonesia"

	if industry and "industry" in available_fields:
		payload["industry"] = industry

	doc = frappe.get_doc(payload)
	doc.insert()
	frappe.db.commit()

	return {
		"ok": True,
		"company": {"name": doc.name, "abbr": doc.abbr, "default_currency": doc.get("default_currency")},
	}

