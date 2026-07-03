import os
from tqdm import tqdm
from sentence_transformers import SentenceTransformer
from db import get_conn

TEXT_DIR = "data/text"
MODEL = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def chunk_text(text, size=3500, overlap=500):
    chunks = []
    i = 0
    while i < len(text):
        chunk = text[i:i+size].strip()
        if chunk:
            chunks.append(chunk)
        i += size - overlap
    return chunks

def source_and_id(filename):
    base = filename.replace(".txt", "")
    source, sid = base.split("_", 1)
    if source == "arxiv":
        sid = sid.replace("_", "/")
    return source, sid

def main():
    conn = get_conn()

    for filename in tqdm(os.listdir(TEXT_DIR)):
        if not filename.endswith(".txt"):
            continue

        source, sid = source_and_id(filename)

        with conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM papers WHERE source=%s AND source_id=%s",
                (source, sid)
            )
            row = cur.fetchone()

        if not row:
            continue

        paper_id = row[0]

        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM paper_chunks WHERE paper_id=%s", (paper_id,))
            if cur.fetchone()[0] > 0:
                continue

        text = open(os.path.join(TEXT_DIR, filename), encoding="utf-8").read()
        chunks = chunk_text(text)
        embeddings = MODEL.encode(chunks, show_progress_bar=False)

        with conn:
            with conn.cursor() as cur:
                for idx, (chunk, emb) in enumerate(zip(chunks, embeddings)):
                    cur.execute("""
                        INSERT INTO paper_chunks
                        (paper_id, chunk_index, section, text, embedding)
                        VALUES (%s,%s,%s,%s,%s)
                        ON CONFLICT (paper_id, chunk_index) DO NOTHING
                    """, (
                        paper_id,
                        idx,
                        "full_text",
                        chunk,
                        emb.tolist()
                    ))

    conn.close()

if __name__ == "__main__":
    main()
