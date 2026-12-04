import zipfile
import pandas as pd
from pypdf import PdfReader

from config import RAW_DIR, ZIP_PATH, DATA_DIR
from src.metadata_map import build_metadata


def unzip_dataset():
    if not ZIP_PATH.exists():
        raise FileNotFoundError(f"Put the zip at: {ZIP_PATH}")
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH) as z:
        z.extractall(RAW_DIR)
    print(f"Unzipped to {RAW_DIR}")


def main():
    if not any(RAW_DIR.rglob("*")):
        unzip_dataset()

    pdfs = sorted(RAW_DIR.rglob("*.pdf"))
    others = [p for p in RAW_DIR.rglob("*") if p.is_file() and p.suffix.lower() != ".pdf"]

    rows = []
    for pdf in pdfs:
        meta = build_metadata(pdf)
        meta["pages"] = len(PdfReader(str(pdf)).pages)
        meta["path"] = str(pdf.relative_to(RAW_DIR))
        rows.append(meta)

    df = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", None)
    pd.set_option("display.max_colwidth", 45)

    print(f"\nFound {len(pdfs)} PDFs\n")
    print(df[["filename", "category", "scope", "state", "version", "effective_date", "pages"]])

    print("\nNon-PDF files (e.g. evaluation questions):")
    for f in others:
        print(" -", f.relative_to(RAW_DIR))

    print("\nCommon vs location:", df["scope"].value_counts().to_dict())
    print("States found:", sorted(df[df.state != "ALL"].state.unique()))

    out = DATA_DIR / "metadata_table.csv"
    df.to_csv(out, index=False)
    print(f"\nSaved table to {out}")


if __name__ == "__main__":
    main()