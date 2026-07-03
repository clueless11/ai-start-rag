#!/usr/bin/env bash
set -euo pipefail

: "${DATABASE_URL:?DATABASE_URL is required}"

mkdir -p data/pdfs data/raw data/text data/models

echo "[1/7] Running database schema..."
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f src/schema.sql

echo "[2/7] Ingesting arXiv metadata..."
python3 src/ingest_arxiv.py

echo "[3/7] Ingesting NeurIPS metadata..."
python3 src/ingest_neurips.py

echo "[4/7] Downloading PDFs..."
python3 src/download_pdfs.py

echo "[5/7] Parsing PDFs..."
python3 src/parse_pdfs.py

echo "[6/7] Embedding chunks..."
python3 src/embed_chunks.py

echo "[7/7] Test search..."
python3 src/search.py "RAG agents tool use memory planning"

echo "Pipeline complete."
