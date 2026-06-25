import chromadb
from pathlib import Path

DB_PATH = str(Path("~/PycharmProjects/arxiv_plugin/chroma_db"))
_client = None
_collection = None


def get_collection():
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=DB_PATH)
        _collection = _client.get_or_create_collection(name="papers")
    return _collection


def search_papers(query: str, n_results: int = 5, cluster: str = None) -> list[dict]:
    collection = get_collection()
    where = {"cluster": cluster} if cluster else None
    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        where=where
    )

    chunks = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        chunks.append({
            "title": meta["title"],
            "authors": meta["authors"],
            "year": meta["year"],
            "section": meta["section"],
            "cluster": meta["cluster"],
            "text": doc,
        })
    return chunks