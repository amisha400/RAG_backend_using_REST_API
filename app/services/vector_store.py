from functools import lru_cache
from uuid import uuid4

import httpx

from app.config import get_settings


@lru_cache
def get_client() -> httpx.Client:
    """HTTP client for the Qdrant REST API."""
    settings = get_settings()
    headers = {"api-key": settings.qdrant_api_key} if settings.qdrant_api_key else {}
    return httpx.Client(base_url=settings.qdrant_url, headers=headers, timeout=60)


def collection_exists(name: str) -> bool:
    response = get_client().get(f"/collections/{name}/exists")
    response.raise_for_status()
    return bool(response.json()["result"]["exists"])


def store_chunks(
    document_id: str, chunks: list[str], vectors: list[list[float]]
) -> None:
    client = get_client()
    collection = get_settings().qdrant_collection
    if not collection_exists(collection):
        client.put(
            f"/collections/{collection}",
            json={"vectors": {"size": len(vectors[0]), "distance": "Cosine"}},
        ).raise_for_status()
    points = [
        {
            "id": str(uuid4()),
            "vector": vector,
            "payload": {"document_id": document_id, "text": chunk},
        }
        for chunk, vector in zip(chunks, vectors)
    ]
    client.put(
        f"/collections/{collection}/points",
        params={"wait": "true"},
        json={"points": points},
    ).raise_for_status()


def search_chunks(vector: list[float], limit: int = 4) -> list[str]:
    """Return the text of the chunks most similar to the query vector."""
    collection = get_settings().qdrant_collection
    if not collection_exists(collection):
        return []
    response = get_client().post(
        f"/collections/{collection}/points/query",
        json={"query": vector, "limit": limit, "with_payload": True},
    )
    response.raise_for_status()
    return [
        str(point["payload"]["text"]) for point in response.json()["result"]["points"]
    ]