
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

from config import CHROMA_DIR, COLLECTION_NAME, CHUNK_SIZE, CHUNK_OVERLAP
from src.ingest_pdfs import load_all_pdfs
from src.vectorstore import get_embeddings


def chunk_documents(docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    # Give every chunk a position number within its file
    counters = {}
    for c in chunks:
        name = c.metadata["filename"]
        counters[name] = counters.get(name, 0) + 1
        c.metadata["chunk_id"] = counters[name]
    return chunks


def build_vectorstore():
    docs = load_all_pdfs()
    chunks = chunk_documents(docs)
    print(f"{len(docs)} pages -> {len(chunks)} chunks")

    embeddings = get_embeddings()

    # Start clean so re-running never creates duplicates
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    existing = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR),
    )
    try:
        existing.delete_collection()
    except Exception:
        pass

    vs = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
    )
    print(f"Stored {vs._collection.count()} chunks in ChromaDB at {CHROMA_DIR}")
    return vs


if __name__ == "__main__":
    build_vectorstore()