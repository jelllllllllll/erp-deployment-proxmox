#!/usr/bin/env bash
set -euo pipefail

SITE_NAME="${1:-budijuarto.com}"
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.tunnel.yml}"
ENV_FILE="${ENV_FILE:-.env.production}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOGO_PATH="${LOGO_PATH:-$ROOT_DIR/branding/suncurate-logo.svg}"
ICON_PATH="${ICON_PATH:-$ROOT_DIR/branding/suncurate-icon.svg}"
FAVICON_PATH="${FAVICON_PATH:-$ROOT_DIR/branding/suncurate-favicon.svg}"

for asset in "$LOGO_PATH" "$ICON_PATH" "$FAVICON_PATH"; do
  if [[ ! -f "$asset" ]]; then
    echo "Branding asset not found: $asset" >&2
    exit 1
  fi
done

BACKEND_CONTAINER_ID="$(docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" ps -q backend)"

if [[ -z "$BACKEND_CONTAINER_ID" ]]; then
  echo "Backend container is not running for compose file $COMPOSE_FILE" >&2
  exit 1
fi

docker cp "$LOGO_PATH" "${BACKEND_CONTAINER_ID}:/tmp/suncurate-logo.svg"
docker cp "$ICON_PATH" "${BACKEND_CONTAINER_ID}:/tmp/suncurate-icon.svg"
docker cp "$FAVICON_PATH" "${BACKEND_CONTAINER_ID}:/tmp/suncurate-favicon.svg"

docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" exec -T backend bash -lc "cat >/home/frappe/frappe-bench/apps/erpnext/erpnext/tmp_suncurate_branding.py <<'PY'
from pathlib import Path

import frappe
from frappe.utils.file_manager import save_file

BRAND_NAME = 'Suncurate'


def _upload_asset(path, filename):
    file_doc = save_file(
        filename,
        Path(path).read_bytes(),
        'Website Settings',
        'Website Settings',
        is_private=0,
    )
    return file_doc.file_url if hasattr(file_doc, 'file_url') else file_doc.get('file_url')


def _set_single_fields(doctype, values):
    meta = frappe.get_meta(doctype)
    available_fields = {df.fieldname for df in meta.fields}
    for fieldname, value in values.items():
        if fieldname in available_fields:
            frappe.db.set_single_value(doctype, fieldname, value)


def run():
    logo_url = _upload_asset('/tmp/suncurate-logo.svg', 'suncurate-logo.svg')
    icon_url = _upload_asset('/tmp/suncurate-icon.svg', 'suncurate-icon.svg')
    favicon_url = _upload_asset('/tmp/suncurate-favicon.svg', 'suncurate-favicon.svg')

    frappe.db.set_single_value('System Settings', 'app_name', BRAND_NAME)

    brand_html = (
        f'<img src=\"{logo_url}\" alt=\"{BRAND_NAME}\" '
        'style=\"height: 28px; width: auto; display: inline-block;\">'
    )

    if frappe.db.exists('DocType', 'Website Settings'):
        _set_single_fields(
            'Website Settings',
            {
                'app_name': BRAND_NAME,
                'app_logo': logo_url,
                'brand_html': brand_html,
                'favicon': favicon_url,
                'splash_image': icon_url,
            },
        )

    if frappe.db.exists('DocType', 'Navbar Settings'):
        _set_single_fields(
            'Navbar Settings',
            {
                'app_name': BRAND_NAME,
                'brand_html': brand_html,
            },
        )

    company = frappe.db.get_single_value('Global Defaults', 'default_company')
    if not company:
        companies = frappe.get_all('Company', pluck='name', order_by='creation asc', limit=1)
        company = companies[0] if companies else None

    if company and frappe.get_meta('Company').has_field('company_logo'):
        frappe.db.set_value('Company', company, 'company_logo', logo_url)

    frappe.clear_cache()
    frappe.db.commit()
    return {
        'brand_name': BRAND_NAME,
        'company': company,
        'logo_url': logo_url,
        'icon_url': icon_url,
        'favicon_url': favicon_url,
    }
PY
cd /home/frappe/frappe-bench
bench --site '$SITE_NAME' execute erpnext.tmp_suncurate_branding.run
rm -f /home/frappe/frappe-bench/apps/erpnext/erpnext/tmp_suncurate_branding.py"

echo "Suncurate branding applied for site: $SITE_NAME"
