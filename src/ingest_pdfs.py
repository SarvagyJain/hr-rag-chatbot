from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

from config import RAW_DIR
from src.metadata_map import build_metadata


def load_pdf(pdf_path: Path) -> list[Document]:
    """Load one PDF as one Document per page, with metadata attached."""
    file_meta = build_metadata(pdf_path)
    pages = PyPDFLoader(str(pdf_path)).load()

    docs = []
    for page in pages:
        page_no = page.metadata.get("page", 0) + 1  # PyPDFLoader is 0-indexed
        docs.append(
            Document(
                page_content=page.page_content,
                metadata={**file_meta, "page": page_no},
            )
        )
    return docs


def load_all_pdfs(raw_dir: Path = RAW_DIR) -> list[Document]:
    all_docs = []
    for pdf in sorted(raw_dir.rglob("*.pdf")):
        all_docs.extend(load_pdf(pdf))
    return all_docs


def main():
    docs = load_all_pdfs()
    print(f"Loaded {len(docs)} pages from {len({d.metadata['filename'] for d in docs})} PDFs\n")

    # Per-file summary and empty-page check
    summary = {}
    for d in docs:
        name = d.metadata["filename"]
        s = summary.setdefault(name, {"pages": 0, "empty": 0, "chars": 0})
        s["pages"] += 1
        s["chars"] += len(d.page_content.strip())
        if len(d.page_content.strip()) < 30:
            s["empty"] += 1

    print(f"{'file':55} {'pages':>5} {'empty':>5} {'chars':>7}")
    for name, s in summary.items():
        flag = "  <-- check" if s["empty"] else ""
        print(f"{name:55} {s['pages']:>5} {s['empty']:>5} {s['chars']:>7}{flag}")

    # Sample page
    sample = next(d for d in docs if d.metadata["scope"] == "location")
    print("\n--- SAMPLE PAGE ---")
    print("Metadata:", sample.metadata)
    print("Text preview:\n", sample.page_content[:500])


if __name__ == "__main__":
    main()