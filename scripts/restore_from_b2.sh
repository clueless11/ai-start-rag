#!/usr/bin/env bash
set -euo pipefail

: "${B2_REMOTE:?Set B2_REMOTE, for example: export B2_REMOTE=B2:ai-start-rag}"

service postgresql start >/dev/null 2>&1 || true
mkdir -p /workspace/ai-start-rag/data/pdfs /workspace/backups

echo "Restoring PDFs if present..."
rclone copy "$B2_REMOTE/data/pdfs/" /workspace/ai-start-rag/data/pdfs/ --transfers 8 --checkers 16 || true

echo "Restoring latest database dump if present..."
if rclone lsf "$B2_REMOTE/db/ragdb_latest.sql" >/dev/null 2>&1; then
  rclone copy "$B2_REMOTE/db/ragdb_latest.sql" /workspace/backups/
  su - postgres -c "dropdb ragdb" >/dev/null 2>&1 || true
  su - postgres -c "createdb ragdb"
  su - postgres -c "psql -d ragdb -c 'CREATE EXTENSION IF NOT EXISTS vector;'" >/dev/null 2>&1 || true
  su - postgres -c "psql ragdb" < /workspace/backups/ragdb_latest.sql
  echo "Database restored."
else
  echo "No latest DB backup found. Starting with existing/empty ragdb."
  su - postgres -c "createdb ragdb" >/dev/null 2>&1 || true
fi
