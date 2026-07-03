#!/usr/bin/env bash
set -e

psql \ -f src/schema.sql

python3 src/ingest_arxiv.py
python3 src/ingest_neurips.py
python3 src/download_pdfs.py
python3 src/parse_pdfs.py
python3 src/embed_chunks.py

python3 src/search.py "RAG agents tool use memory planning"
