#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STACK_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
ENV_FILE="${ENV_FILE:-${STACK_DIR}/.env.production}"
COMPOSE_FILE="${COMPOSE_FILE:-${STACK_DIR}/docker-compose.prod.yml}"

if [[ ! -f "${ENV_FILE}" ]]; then
	echo "Missing env file: ${ENV_FILE}"
	echo "Copy deploy/proxmox/.env.production.example to deploy/proxmox/.env.production first."
	exit 1
fi

set -a
# shellcheck disable=SC1090
source "${ENV_FILE}"
set +a

if [[ -z "${SITE_NAME:-}" ]]; then
	echo "SITE_NAME is not set in ${ENV_FILE}"
	exit 1
fi

TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
TMP_DIR="/tmp/${SITE_NAME//./-}-backup-${TIMESTAMP}"
OUTPUT_DIR="${STACK_DIR}/backups/${TIMESTAMP}"
OUTPUT_FILE="${OUTPUT_DIR}/${SITE_NAME//./-}-backup-${TIMESTAMP}.tar.gz"

mkdir -p "${OUTPUT_DIR}"

docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" exec -T backend \
	bash -lc "rm -rf '${TMP_DIR}' && mkdir -p '${TMP_DIR}' && bench --site '${SITE_NAME}' backup --with-files --compress --backup-path '${TMP_DIR}' >/dev/null"

docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" exec -T backend \
	bash -lc "tar -C /tmp -czf - '$(basename "${TMP_DIR}")'" > "${OUTPUT_FILE}"

docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" exec -T backend \
	bash -lc "find '${TMP_DIR}' -maxdepth 1 -type f -printf '%f\n' | sort"

docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" exec -T backend \
	bash -lc "rm -rf '${TMP_DIR}'"

echo
echo "Backup archive created:"
echo "${OUTPUT_FILE}"
