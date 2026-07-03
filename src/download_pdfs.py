import os
import requests
from tqdm import tqdm
from db import get_conn

PDF_DIR = "data/pdfs"
os.makedirs(PDF_DIR, exist_ok=True)

def safe_name(source, source_id):
    return f"{source}_{source_id.replace('/', '_')}.pdf"

def main(limit=2000):
    conn = get_conn()

    with conn.cursor() as cur:
        cur.execute("""
            SELECT id, source, source_id, pdf_url
            FROM papers
            WHERE pdf_url IS NOT NULL
            ORDER BY id
            LIMIT %s
        """, (limit,))
        rows = cur.fetchall()

    for paper_id, source, source_id, pdf_url in tqdm(rows):
        path = os.path.join(PDF_DIR, safe_name(source, source_id))

        if os.path.exists(path):
            continue

        try:
            r = requests.get(pdf_url, timeout=60)
            r.raise_for_status()

            if not r.content.startswith(b"%PDF"):
                continue

            with open(path, "wb") as f:
                f.write(r.content)

        except Exception as e:
            print("FAILED", paper_id, pdf_url, e)

    conn.close()

if __name__ == "__main__":
    main()
