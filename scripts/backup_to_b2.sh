#!/usr/bin/env bash
set -euo pipefail

: "${B2_REMOTE:?Set B2_REMOTE, for example: export B2_REMOTE=B2:ai-start-rag}"

service postgresql start >/dev/null 2>&1 || true
mkdir -p /workspace/backups

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
DB_DUMP="/workspace/backups/ragdb_${STAMP}.sql"
LATEST_DB="/workspace/backups/ragdb_latest.sql"

su - postgres -c "pg_dump ragdb" > "$DB_DUMP"
cp "$DB_DUMP" "$LATEST_DB"

echo "Uploading database backup..."
rclone copy "$DB_DUMP" "$B2_REMOTE/db/"
rclone copy "$LATEST_DB" "$B2_REMOTE/db/"

echo "Uploading PDFs and project data..."
rclone copy /workspace/ai-start-rag/data/pdfs "$B2_REMOTE/data/pdfs/" --transfers 8 --checkers 16 || true
rclone copy /workspace/ai-start-rag "$B2_REMOTE/code-backup/" \
  --exclude '.git/**' \
  --exclude '__pycache__/**' \
  --exclude '*.pyc' \
  --exclude 'data/postgres/**' \
  --transfers 8 --checkers 16

echo "Backup complete: $B2_REMOTE"
