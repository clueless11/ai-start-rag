CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS papers (
  id BIGSERIAL PRIMARY KEY,
  source TEXT NOT NULL,
  source_id TEXT NOT NULL,
  title TEXT,
  abstract TEXT,
  authors TEXT[],
  published_date DATE,
  updated_date DATE,
  venue TEXT,
  year INT,
  url TEXT,
  pdf_url TEXT,
  categories TEXT[],
  raw_json JSONB,
  created_at TIMESTAMP DEFAULT now(),
  UNIQUE(source, source_id)
);

CREATE TABLE IF NOT EXISTS paper_chunks (
  id BIGSERIAL PRIMARY KEY,
  paper_id BIGINT REFERENCES papers(id) ON DELETE CASCADE,
  chunk_index INT,
  section TEXT,
  text TEXT,
  embedding vector(384),
  created_at TIMESTAMP DEFAULT now(),
  UNIQUE(paper_id, chunk_index)
);
