#!/usr/bin/env bash
set -euo pipefail

export DATABASE_URL="${DATABASE_URL:-postgresql://postgres:postgres@localhost:5432/ragdb}"
export HF_HOME="${HF_HOME:-/workspace/data/models/huggingface}"

# Start local PostgreSQL inside the RunPod container.
service postgresql start >/dev/null 2>&1 || true

# Make local TCP auth simple and deterministic for the app.
su - postgres -c "psql -tc \"SELECT 1\"" >/dev/null 2>&1 || true
su - postgres -c "psql -c \"ALTER USER postgres PASSWORD 'postgres';\"" >/dev/null 2>&1 || true

# Create DB if needed.
su - postgres -c "createdb ragdb" >/dev/null 2>&1 || true

# Create pgvector extension if available.
su - postgres -c "psql -d ragdb -c 'CREATE EXTENSION IF NOT EXISTS vector;'" >/dev/null 2>&1 || true

mkdir -p /workspace/data/pdfs /workspace/data/raw /workspace/data/text /workspace/data/models

exec "$@"
