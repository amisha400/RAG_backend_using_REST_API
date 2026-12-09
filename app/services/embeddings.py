from functools import lru_cache

from fastembed import TextEmbedding

from app.config import get_settings


@lru_cache
def get_embedding_model() -> TextEmbedding:
    return TextEmbedding(model_name=get_settings().embedding_model)


def embed_texts(texts: list[str]) -> list[list[float]]:
    return [vector.tolist() for vector in get_embedding_model().embed(texts)]
