#!/bin/sh
# Usage: DATABASE_URL=... sh scripts/backup_postgres.sh backups/
set -eu
OUT_DIR="${1:-backups}"; mkdir -p "$OUT_DIR"
STAMP=$(date -u +%Y%m%dT%H%M%SZ)
pg_dump "$DATABASE_URL" --format=custom --file="$OUT_DIR/crash_lab_$STAMP.dump"
echo "backup written: $OUT_DIR/crash_lab_$STAMP.dump"
