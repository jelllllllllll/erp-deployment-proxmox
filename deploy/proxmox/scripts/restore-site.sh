#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
	echo "Usage: $0 /path/to/site-backup.tar.gz"
	exit 1
fi

BACKUP_INPUT="$1"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STACK_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${ENV_FILE:-${STACK_DIR}/.env.production}"
COMPOSE_FILE="${COMPOSE_FILE:-${STACK_DIR}/docker-compose.prod.yml}"

if [[ ! -f "${ENV_FILE}" ]]; then
	echo "Missing env file: ${ENV_FILE}"
	echo "Copy deploy/proxmox/.env.production.example to deploy/proxmox/.env.production first."
	exit 1
fi

if [[ ! -e "${BACKUP_INPUT}" ]]; then
	echo "Backup path not found: ${BACKUP_INPUT}"
	exit 1
fi

set -a
# shellcheck disable=SC1090
source "${ENV_FILE}"
set +a

if [[ -z "${SITE_NAME:-}" || -z "${DB_ROOT_PASSWORD:-}" || -z "${ADMIN_PASSWORD:-}" ]]; then
	echo "SITE_NAME, DB_ROOT_PASSWORD, and ADMIN_PASSWORD must be set in ${ENV_FILE}"
	exit 1
fi

WORK_DIR="$(mktemp -d)"
trap 'rm -rf "${WORK_DIR}"' EXIT

if [[ -d "${BACKUP_INPUT}" ]]; then
	cp -R "${BACKUP_INPUT}/." "${WORK_DIR}/"
else
	tar -xzf "${BACKUP_INPUT}" -C "${WORK_DIR}"
fi

BACKUP_DIR="$(find "${WORK_DIR}" -type f -name '*-database.sql.gz' -printf '%h\n' | head -n 1)"

if [[ -z "${BACKUP_DIR}" ]]; then
	echo "Could not locate ERPNext backup files inside ${BACKUP_INPUT}"
	exit 1
fi

DB_FILE="$(find "${BACKUP_DIR}" -maxdepth 1 -type f -name '*-database.sql.gz' | head -n 1)"
PUBLIC_FILE="$(find "${BACKUP_DIR}" -maxdepth 1 -type f -name '*-files.tgz' ! -name '*-private-files.tgz' | head -n 1)"
PRIVATE_FILE="$(find "${BACKUP_DIR}" -maxdepth 1 -type f -name '*-private-files.tgz' | head -n 1)"

if [[ -z "${DB_FILE}" || -z "${PUBLIC_FILE}" || -z "${PRIVATE_FILE}" ]]; then
	echo "Backup archive is incomplete. Required: database.sql.gz, files.tgz, private-files.tgz"
	exit 1
fi

BACKEND_CONTAINER_ID="$(docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" ps -q backend)"

if [[ -z "${BACKEND_CONTAINER_ID}" ]]; then
	echo "Backend container is not running. Start the stack first."
	exit 1
fi

docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" stop frontend websocket scheduler queue-short queue-long

RESTORE_DIR="/tmp/restore-${SITE_NAME//./-}"
docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" exec -T backend \
	bash -lc "rm -rf '${RESTORE_DIR}' && mkdir -p '${RESTORE_DIR}'"

docker cp "${DB_FILE}" "${BACKEND_CONTAINER_ID}:${RESTORE_DIR}/$(basename "${DB_FILE}")"
docker cp "${PUBLIC_FILE}" "${BACKEND_CONTAINER_ID}:${RESTORE_DIR}/$(basename "${PUBLIC_FILE}")"
docker cp "${PRIVATE_FILE}" "${BACKEND_CONTAINER_ID}:${RESTORE_DIR}/$(basename "${PRIVATE_FILE}")"

docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" exec -T backend \
	bash -lc "[ -d '/home/frappe/frappe-bench/sites/${SITE_NAME}' ]"

docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" exec -T backend \
	bash -lc "bench --site '${SITE_NAME}' restore '${RESTORE_DIR}/$(basename "${DB_FILE}")' --db-root-username root --db-root-password '${DB_ROOT_PASSWORD}' --admin-password '${ADMIN_PASSWORD}' --with-public-files '${RESTORE_DIR}/$(basename "${PUBLIC_FILE}")' --with-private-files '${RESTORE_DIR}/$(basename "${PRIVATE_FILE}")' --force"

docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" exec -T backend \
	bash -lc "bench --site '${SITE_NAME}' migrate && bench --site '${SITE_NAME}' clear-cache"

docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" exec -T backend \
	bash -lc "rm -rf '${RESTORE_DIR}'"

docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" up -d frontend websocket scheduler queue-short queue-long

echo
echo "Restore finished for site: ${SITE_NAME}"
echo "Validate HTTPS, login, scheduler, and custom workspaces before switching traffic fully."
