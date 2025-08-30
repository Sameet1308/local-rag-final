import os
from typing import List

import requests

# Load environment variables
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen2.5:3b-instruct")


def _embed_via_embed_endpoint(text: str) -> List[float]:
    """Call the newer Ollama /api/embed endpoint for a single string."""
    resp = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={"model": EMBED_MODEL, "input": text},
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()
    # Response may be {"embedding": [...] } or {"embeddings": [[...]] }
    if isinstance(data, dict):
        if "embedding" in data and isinstance(data["embedding"], list):
            return data["embedding"]
        if "embeddings" in data and isinstance(data["embeddings"], list) and data["embeddings"]:
            return data["embeddings"][0]
    raise RuntimeError(f"Unexpected response from /api/embed: {data!r}")


def _embed_via_embeddings_endpoint(text: str) -> List[float]:
    """Fallback to the older Ollama /api/embeddings endpoint."""
    resp = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text},
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()
    # Response may be {"embedding": ...} or {"data": [{"embedding": ...}, ...] }
    if isinstance(data, dict):
        if "embedding" in data and isinstance(data["embedding"], list):
            return data["embedding"]
        if (
            "data" in data
            and isinstance(data["data"], list)
            and data["data"]
            and "embedding" in data["data"][0]
        ):
            return data["data"][0]["embedding"]
    raise RuntimeError(f"Unexpected response from /api/embeddings: {data!r}")


def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for a list of strings.  Each string is processed
    individually.  Empty strings return an empty list.  The function
    tries the /api/embed endpoint first and falls back to /api/embeddings
    if it fails.
    """
    results: List[List[float]] = []
    for t in texts:
        t = (t or "").strip()
        if not t:
            results.append([])
            continue
        try:
            vec = _embed_via_embed_endpoint(t)
        except Exception:
            # Fallback to the older endpoint
            vec = _embed_via_embeddings_endpoint(t)
        results.append(vec)
    return results


def chat_completion(prompt: str) -> str:
    """
    Call the Ollama chat API to complete a message.  A simple system message
    instructs the model to be helpful and precise.
    """
    resp = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": LLM_MODEL,
            "messages": [
                {"role": "system", "content": "You are a helpful and precise assistant."},
                {"role": "user", "content": prompt},
            ],
            "stream": False,
        },
        timeout=300,
    )
    resp.raise_for_status()
    data = resp.json()
    return data.get("message", {}).get("content", "").strip()