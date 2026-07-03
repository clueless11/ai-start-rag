import re
import json
import requests
from bs4 import BeautifulSoup
from tqdm import tqdm
from db import get_conn

BASE = "https://papers.nips.cc"

def clean(s):
    return re.sub(r"\s+", " ", s or "").strip()

def soup(url):
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return BeautifulSoup(r.text, "lxml")

def main():
    conn = get_conn()

    with conn:
        with conn.cursor() as cur:
            for year in range(2020, 2026):
                page = soup(f"{BASE}/paper_files/paper/{year}")

                links = []
                for a in page.find_all("a", href=True):
                    href = a["href"]
                    if f"/paper_files/paper/{year}/hash/" in href:
                        links.append(BASE + href)

                for paper_url in tqdm(sorted(set(links)), desc=f"NeurIPS {year}"):
                    ps = soup(paper_url)

                    h4 = ps.find("h4")
                    title = clean(h4.get_text()) if h4 else ""

                    authors = []
                    for i in ps.find_all("i"):
                        txt = clean(i.get_text())
                        if "," in txt:
                            authors = [clean(x) for x in txt.split(",")]
                            break

                    abstract = ""
                    abs_header = ps.find(string=re.compile("Abstract"))
                    if abs_header and abs_header.parent:
                        p = abs_header.parent.find_next("p")
                        if p:
                            abstract = clean(p.get_text())

                    pdf_url = None
                    for a in ps.find_all("a", href=True):
                        if a["href"].endswith(".pdf") or "Paper" in a.get_text():
                            href = a["href"]
                            pdf_url = BASE + href if href.startswith("/") else href
                            break

                    source_id = paper_url.rstrip("/").split("/")[-1]

                    cur.execute("""
                        INSERT INTO papers
                        (source, source_id, title, abstract, authors, published_date,
                         venue, year, url, pdf_url, raw_json)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                        ON CONFLICT (source, source_id)
                        DO UPDATE SET
                          title = EXCLUDED.title,
                          abstract = EXCLUDED.abstract,
                          pdf_url = EXCLUDED.pdf_url
                    """, (
                        "neurips",
                        source_id,
                        title,
                        abstract,
                        authors,
                        f"{year}-12-01",
                        "NeurIPS",
                        year,
                        paper_url,
                        pdf_url,
                        json.dumps({"paper_url": paper_url})
                    ))

    conn.close()

if __name__ == "__main__":
    main()
