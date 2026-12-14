import re
from pathlib import Path

import chromadb
from pypdf import PdfReader

COLLECTION_NAME = "product_manuals"
CHROMA_DIR = Path(__file__).resolve().parent / "chroma_db"
MANUALS_DIR = (
    Path(__file__).resolve().parent.parent.parent / "frontend" / "public" / "manuals"
)
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
HEADINGS = {"How to Use", "Troubleshooting", "Warranty"}


# Read every PDF manual from the manuals folder
def load_manuals(manuals_dir: Path = MANUALS_DIR) -> list[dict]:
    manuals = []
    if not manuals_dir.exists():
        return manuals

    for pdf_path in sorted(manuals_dir.glob("*.pdf")):
        reader = PdfReader(str(pdf_path))
        raw_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        product_name = pdf_path.stem.replace("-", " ").title()
        for line in raw_text.splitlines():
            if "- Official Product Manual" in line:
                product_name = line.split("- Official Product Manual")[0].strip()
                break
        manuals.append(
            {
                "file_name": pdf_path.name,
                "product": product_name,
                "raw_text": raw_text,
            }
        )
    return manuals


# Remove learning boilerplate and extra whitespace from manual text
def clean_text(raw_text: str) -> str:
    cleaned_lines = []
    for line in raw_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped == "Synthetic manual for learning":
            continue
        stripped = re.sub(r"\s+", " ", stripped)
        cleaned_lines.append(stripped)
    return "\n".join(cleaned_lines)


# Cut cleaned manual text into chunks by exact section headings
def split_into_chunks(product: str, cleaned_text: str) -> list[dict]:
    sections: list[tuple[str, list[str]]] = []
    current_section = "Overview"
    current_lines: list[str] = []

    for line in cleaned_text.splitlines():
        if line in HEADINGS:
            if current_lines:
                sections.append((current_section, current_lines))
            current_section = line
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_section, current_lines))

    chunks = []
    for section, lines in sections:
        body = " ".join(lines).strip()
        if not body:
            continue
        if len(body) <= CHUNK_SIZE:
            parts = [body]
        else:
            parts = []
            start = 0
            while start < len(body):
                parts.append(body[start : start + CHUNK_SIZE].strip())
                start += CHUNK_SIZE - CHUNK_OVERLAP

        for part in parts:
            chunks.append(
                {
                    "section": section,
                    "text": f"Product: {product} | Section: {section}\n{part}",
                }
            )
    return chunks


# Attach product, section, file_name metadata and a unique sequential id to each chunk
def build_metadata(file_name: str, product: str, raw_chunks: list[dict]) -> list[dict]:
    prepared = []
    counter = 1
    for item in raw_chunks:
        section = item["section"]
        chunk_id = f"{file_name}-{section}-{counter}"
        counter += 1
        prepared.append(
            {
                "id": chunk_id,
                "document": item["text"],
                "metadata": {
                    "product": product,
                    "section": section,
                    "file_name": file_name,
                },
            }
        )
    return prepared


# Store all prepared chunks in the persistent Chroma DB collection
def store_in_chroma(chunks: list[dict]) -> int:
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    collection.upsert(
        ids=[c["id"] for c in chunks],
        documents=[c["document"] for c in chunks],
        metadatas=[c["metadata"] for c in chunks],
    )
    return len(chunks)


# Run one sample search against Chroma DB and print the best match
def run_sample_search(question: str = "What is the warranty for Wireless Mouse?") -> None:
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    results = collection.query(query_texts=[question], n_results=1)
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    if docs:
        print(f"Sample query: {question}")
        print(f"Best match ({metas[0]}): {docs[0]}")
    else:
        print("No results found in Chroma DB.")


# Orchestrate loading, cleaning, chunking, uniqueness check, storing, and sample search
def main() -> None:
    manuals = load_manuals()
    if not manuals:
        print("No PDF manuals found.")
        return

    all_chunks: list[dict] = []
    for manual in manuals:
        cleaned = clean_text(manual["raw_text"])
        raw_chunks = split_into_chunks(manual["product"], cleaned)
        all_chunks.extend(build_metadata(manual["file_name"], manual["product"], raw_chunks))

    ids = [c["id"] for c in all_chunks]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate chunk IDs detected. Aborting storage.")

    stored_count = store_in_chroma(all_chunks)
    print(f"Stored {stored_count} chunks in Chroma DB.")
    run_sample_search()


if __name__ == "__main__":
    main()
