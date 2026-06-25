import re
import frontmatter
import chromadb
from pathlib import Path

USEFUL_SECTIONS = {"Abstract", "Summary", "Key Findings", "Methodology", "Relevance"}


def clean_obsidian(text: str) -> str:
    text = re.sub(r'>\s*\[!\w+\]\s*\n', '', text)
    text = re.sub(r'>\s*', '', text)
    text = re.sub(r'\^\w+$', '', text, flags=re.MULTILINE)
    return text.strip()


def parse_sections(content: str) -> dict[str, str]:
    sections = {}
    pattern = re.compile(r'^## (.+)$', re.MULTILINE)
    matches = list(pattern.finditer(content))

    for i, match in enumerate(matches):
        title = match.group(1).strip()
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        text = clean_obsidian(content[start:end])
        if title in USEFUL_SECTIONS and text:
            sections[title] = text

    return sections


client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(name="papers")

vault = Path.home() / "Documents/ScientificData"
def index_vault(cluster: str = None) -> dict:
    global vault, client, collection
    pattern = f"raw/{cluster}/**/*.md" if cluster else "raw/**/*.md"
    indexed = 0
    skipped = 0

    for md_file in vault.glob(pattern):
        post = frontmatter.load(md_file)
        meta = post.metadata
        sections = parse_sections(post.content)

        for section_name, text in sections.items():
            chunk_id = f"{md_file.stem}::{section_name}"
            existing = collection.get(ids=[chunk_id])
            if existing["ids"]:
                skipped += 1
                continue
            collection.upsert(
                ids=[chunk_id],
                documents=[text],
                metadatas=[{
                    "title": meta.get("title", ""),
                    "authors": meta.get("authors", ""),
                    "year": str(meta.get("year", "")),
                    "doi": meta.get("doi", ""),
                    "cluster": meta.get("topic_cluster", ""),
                    "section": section_name,
                    "source_file": md_file.name,
                }]
            )
            indexed += 1

    return {"indexed": indexed, "skipped": skipped, "total": collection.count()}