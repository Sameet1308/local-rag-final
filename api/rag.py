import os
from typing import List

import chromadb
from chromadb.config import Settings

from utils import embed_texts

# Chroma configuration is loaded from environment.  Since we use the
# in-process PersistentClient, CHROMA_PATH and CHROMA_COLLECTION point
# to a directory and a collection name, respectively.  These defaults
# correspond to the volume mounts in docker-compose.yml.
CHROMA_PATH = os.getenv("CHROMA_PATH", "/app/data/chroma")
COLLECTION_NAME = os.getenv("CHROMA_COLLECTION", "local_rag")


def get_client() -> chromadb.Client:
    """Return a persistent Chroma client that stores its data on disk."""
    return chromadb.PersistentClient(
        path=CHROMA_PATH,
        settings=Settings(allow_reset=True),
    )


def get_collection() -> chromadb.api.models.Collection:
    """
    Retrieve the existing collection or create a new one if it does not exist.
    The collection uses cosine distance by default.
    """
    client = get_client()
    try:
        return client.get_collection(name=COLLECTION_NAME)
    except Exception:
        return client.create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )


def add_chunks(chunks: List[str], metadatas: List[dict]) -> int:
    """
    Given a list of text chunks and parallel metadata objects, embed and add
    them to the Chroma collection.  Empty chunks or chunks that fail to
    produce an embedding are skipped.  Returns the number of successfully
    added records.
    """
    # Remove blank chunks
    pairs = [(c.strip(), m) for c, m in zip(chunks, metadatas) if c and c.strip()]
    if not pairs:
        return 0

    clean_chunks, clean_metas = zip(*pairs)
    embeddings = embed_texts(list(clean_chunks))

    # Filter out any failed/empty embeddings to keep Chroma happy
    final_records = [
        (doc, meta, vec)
        for doc, meta, vec in zip(clean_chunks, clean_metas, embeddings)
        if isinstance(vec, list) and vec
    ]
    if not final_records:
        raise RuntimeError("No embeddings were produced for the provided chunks")

    docs, metas, vecs = zip(*final_records)
    col = get_collection()
    start = col.count()
    ids = [f"doc-{start + i}" for i in range(len(docs))]
    col.add(documents=list(docs), embeddings=list(vecs), metadatas=list(metas), ids=ids)
    return len(docs)


def search(query: str, k: int = 6) -> List[str]:
    """
    Embed the query string and search the collection for the top k most similar
    documents.  Returns the list of document strings (text chunks).
    """
    if not query:
        return []
    query_vec = embed_texts([query])[0]
    if not query_vec:
        return []
    col = get_collection()
    res = col.query(query_embeddings=[query_vec], n_results=k)
    # The result is a dict with keys: ids, distances, embeddings, documents, metadatas
    return res.get("documents", [[]])[0]