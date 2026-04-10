#!/usr/bin/env bash
set -euo pipefail

SITE_NAME="${1:-budijuarto.com}"
SOURCE_SCRIPT="${2:-/home/budi/erpnext/apply_sales_karyawan_customization.py}"
COMPOSE_FILE="${COMPOSE_FILE:-docker-compose.tunnel.yml}"
ENV_FILE="${ENV_FILE:-.env.production}"

if [[ ! -f "$SOURCE_SCRIPT" ]]; then
  echo "Sales Karyawan script not found: $SOURCE_SCRIPT" >&2
  exit 1
fi

BACKEND_CONTAINER_ID="$(docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" ps -q backend)"

if [[ -z "$BACKEND_CONTAINER_ID" ]]; then
  echo "Backend container is not running for compose file $COMPOSE_FILE" >&2
  exit 1
fi

docker cp "$SOURCE_SCRIPT" "${BACKEND_CONTAINER_ID}:/tmp/apply_sales_karyawan_customization.py"

docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" exec -T backend bash -lc "cd /home/frappe/frappe-bench && bench set-config -g server_script_enabled 1"

docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" exec -T backend bash -lc "cat >/home/frappe/frappe-bench/apps/erpnext/erpnext/tmp_sales_karyawan_reapply.py <<'PY'
import importlib.util


def run():
    spec = importlib.util.spec_from_file_location(
        'sales_karyawan_setup',
        '/tmp/apply_sales_karyawan_customization.py',
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.run()
PY
cd /home/frappe/frappe-bench
bench --site '$SITE_NAME' execute erpnext.tmp_sales_karyawan_reapply.run
rm -f /home/frappe/frappe-bench/apps/erpnext/erpnext/tmp_sales_karyawan_reapply.py"

docker compose --env-file "$ENV_FILE" -f "$COMPOSE_FILE" exec -T backend bash -lc "bench --site '$SITE_NAME' enable-scheduler"

echo "Sales Karyawan customization reapplied for site: $SITE_NAME"
