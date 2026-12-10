#!/usr/bin/env bash
set -euo pipefail
umask 077

# Regular Postgres dump using the running docker-compose Postgres container.
# The dump file is created on the host (not inside the container), so it survives container recreation.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

COMPOSE_FILE="${COMPOSE_FILE:-$ROOT_DIR/docker-compose.yml}"
BACKUP_DIR="${BACKUP_DIR:-$ROOT_DIR/backups}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker is not installed (or not in PATH)" >&2
  exit 1
fi

if ! command -v gzip >/dev/null 2>&1; then
  echo "gzip is not installed (or not in PATH)" >&2
  exit 1
fi

mkdir -p "$BACKUP_DIR"

COMPOSE=(docker compose --project-directory "$ROOT_DIR")
IFS=':' read -r -a COMPOSE_FILES <<< "$COMPOSE_FILE"
for file in "${COMPOSE_FILES[@]}"; do
  COMPOSE+=(-f "$file")
done

# A backup must not recreate or reconfigure the running database container.
PGUSER="$("${COMPOSE[@]}" exec -T --interactive=false postgres sh -lc 'printf %s "${POSTGRES_USER:-innopolis}"')"
PGDB="$("${COMPOSE[@]}" exec -T --interactive=false postgres sh -lc 'printf %s "${POSTGRES_DB:-innopolis_taxi}"')"
if [[ ! "$PGDB" =~ ^[A-Za-z0-9_]+$ ]]; then
  echo "Unsupported database name for backup filenames" >&2
  exit 1
fi

# Wait until Postgres is ready (up to ~30s).
READY=false
for _ in {1..30}; do
  if "${COMPOSE[@]}" exec -T --interactive=false postgres pg_isready -U "$PGUSER" -d "$PGDB" >/dev/null 2>&1; then
    READY=true
    break
  fi
  sleep 1
done
if [[ "$READY" != true ]]; then
  echo "Postgres did not become ready" >&2
  exit 1
fi

TS="$(date -u +%Y%m%d_%H%M%S)"
OUT="$BACKUP_DIR/${PGDB}_${TS}.sql.gz"
TEMP_FILE="$(mktemp "$BACKUP_DIR/.${PGDB}_${TS}.XXXXXX")"
trap 'rm -- "$TEMP_FILE"' EXIT

"${COMPOSE[@]}" exec -T --interactive=false postgres \
  pg_dump -U "$PGUSER" -d "$PGDB" --no-owner --no-acl \
  | gzip -9 > "$TEMP_FILE"
gzip -t "$TEMP_FILE"
mv "$TEMP_FILE" "$OUT"
trap - EXIT

# Rotate old backups.
find "$BACKUP_DIR" -type f -name "${PGDB}_*.sql.gz" -mtime +"$RETENTION_DAYS" -delete

echo "Backup created: $OUT"

