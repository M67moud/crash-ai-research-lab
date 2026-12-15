#!/bin/sh
# Usage: DATABASE_URL=... sh scripts/restore_postgres.sh backups/crash_lab_....dump
set -eu
pg_restore --dbname="$DATABASE_URL" --clean --if-exists "$1"
echo "restore complete"
