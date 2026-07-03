from sickle import Sickle
from tqdm import tqdm
from db import get_conn
import json

CATEGORIES = {
    "cs.AI", "cs.CL", "cs.CV", "cs.LG", "cs.MA",
    "cs.RO", "stat.ML", "eess.AS"
}

def main():
    sickle = Sickle("https://export.arxiv.org/oai2")
    records = sickle.ListRecords(
        metadataPrefix="arXiv",
        set="cs",
        from_="2024-01-01"
    )

    conn = get_conn()

    with conn:
        with conn.cursor() as cur:
            for record in tqdm(records):
                m = record.metadata

                source_id = m.get("id", [""])[0]
                title = m.get("title", [""])[0].replace("\n", " ").strip()
                abstract = m.get("abstract", [""])[0].replace("\n", " ").strip()
                authors = m.get("authors", [])
                categories = m.get("categories", [""])[0].split()
                created = m.get("created", [None])[0]
                updated = m.get("updated", [None])[0] if "updated" in m else created

                if not set(categories).intersection(CATEGORIES):
                    continue

                cur.execute("""
                    INSERT INTO papers
                    (source, source_id, title, abstract, authors, published_date,
                     updated_date, venue, year, url, pdf_url, categories, raw_json)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT (source, source_id)
                    DO UPDATE SET
                      title = EXCLUDED.title,
                      abstract = EXCLUDED.abstract,
                      updated_date = EXCLUDED.updated_date,
                      raw_json = EXCLUDED.raw_json
                """, (
                    "arxiv",
                    source_id,
                    title,
                    abstract,
                    authors,
                    created,
                    updated,
                    "arXiv",
                    int(created[:4]) if created else None,
                    f"https://arxiv.org/abs/{source_id}",
                    f"https://arxiv.org/pdf/{source_id}",
                    categories,
                    json.dumps(m)
                ))

    conn.close()

if __name__ == "__main__":
    main()
