import os
import fitz
from tqdm import tqdm

PDF_DIR = "data/pdfs"
TEXT_DIR = "data/text"
os.makedirs(TEXT_DIR, exist_ok=True)

def main():
    for filename in tqdm(os.listdir(PDF_DIR)):
        if not filename.endswith(".pdf"):
            continue

        pdf_path = os.path.join(PDF_DIR, filename)
        txt_path = os.path.join(TEXT_DIR, filename.replace(".pdf", ".txt"))

        if os.path.exists(txt_path):
            continue

        try:
            doc = fitz.open(pdf_path)
            text = ""

            for page in doc:
                text += page.get_text() + "\n"

            doc.close()

            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(text)

        except Exception as e:
            print("FAILED", filename, e)

if __name__ == "__main__":
    main()
