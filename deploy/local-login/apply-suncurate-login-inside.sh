#!/usr/bin/env bash
set -euo pipefail

SITE_NAME="${1:-frontend}"
BENCH_DIR="/home/frappe/frappe-bench"
SITE_DIR="$BENCH_DIR/sites/$SITE_NAME"
FILES_DIR="$SITE_DIR/public/files"
LOGIN_TEMPLATE="$BENCH_DIR/apps/frappe/frappe/www/login.html"
LOGIN_BACKUP="$BENCH_DIR/apps/frappe/frappe/www/login.html.suncurate.bak"
HUB_TEMPLATE="$BENCH_DIR/apps/frappe/frappe/www/suncurate-hub.html"
HUB_PY="$BENCH_DIR/apps/frappe/frappe/www/suncurate-hub.py"
HUB_API="$BENCH_DIR/apps/erpnext/erpnext/tmp_suncurate_hub_api.py"

mkdir -p "$FILES_DIR"

cp /tmp/accurate-bg-login.png "$FILES_DIR/accurate-bg-login.png"
cp /tmp/accurate-login-illustration.svg "$FILES_DIR/accurate-login-illustration.svg"
cp /tmp/suncurate-logo-source.png "$FILES_DIR/suncurate-logo-source.png"
cp /tmp/suncurate-logo.svg "$FILES_DIR/suncurate-logo.svg"
cp /tmp/suncurate-logo-login.svg "$FILES_DIR/suncurate-logo-login.svg"
cp /tmp/suncurate-icon.svg "$FILES_DIR/suncurate-icon.svg"
cp /tmp/suncurate-favicon.svg "$FILES_DIR/suncurate-favicon.svg"

cat >"$BENCH_DIR/apps/erpnext/erpnext/tmp_suncurate_login_setup.py" <<'PY'
import frappe

BRAND_NAME = "Suncurate"
LOGO_URL = "/files/suncurate-logo-source.png"
FAVICON_URL = "/files/suncurate-favicon.svg"
ICON_URL = "/files/suncurate-icon.svg"


def _set_single_fields(doctype, values):
    meta = frappe.get_meta(doctype)
    fieldnames = {df.fieldname for df in meta.fields}
    for fieldname, value in values.items():
        if fieldname in fieldnames:
            frappe.db.set_single_value(doctype, fieldname, value)


def run():
    frappe.db.set_single_value("System Settings", "app_name", BRAND_NAME)

    brand_html = (
        f'<img src="{LOGO_URL}" alt="{BRAND_NAME}" '
        'style="height:28px;width:auto;display:inline-block;">'
    )

    if frappe.db.exists("DocType", "Website Settings"):
        _set_single_fields(
            "Website Settings",
            {
                "app_name": BRAND_NAME,
                "app_logo": LOGO_URL,
                "favicon": FAVICON_URL,
                "splash_image": ICON_URL,
                "disable_signup": 0,
            },
        )

    if frappe.db.exists("DocType", "Navbar Settings"):
        _set_single_fields(
            "Navbar Settings",
            {
                "app_name": BRAND_NAME,
                "brand_html": brand_html,
            },
        )

    frappe.clear_cache()
    frappe.db.commit()
    return {"app_name": BRAND_NAME, "logo": LOGO_URL}
PY

cd "$BENCH_DIR"
bench --site "$SITE_NAME" execute erpnext.tmp_suncurate_login_setup.run
rm -f "$BENCH_DIR/apps/erpnext/erpnext/tmp_suncurate_login_setup.py"

if [[ ! -f "$LOGIN_BACKUP" ]]; then
  cp "$LOGIN_TEMPLATE" "$LOGIN_BACKUP"
fi

cp /tmp/suncurate-login.html "$LOGIN_TEMPLATE"
cp /tmp/suncurate-hub.html "$HUB_TEMPLATE"
cp /tmp/suncurate-hub.py "$HUB_PY"
cp /tmp/suncurate-hub-api.py "$HUB_API"

bench --site "$SITE_NAME" clear-cache >/dev/null

echo "Suncurate login theme applied for site: $SITE_NAME"
