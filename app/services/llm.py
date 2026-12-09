from functools import lru_cache
from typing import Any

from openai import OpenAI
from openai.types.chat import ChatCompletionMessage

from app.config import get_settings


@lru_cache
def get_client() -> OpenAI:
    settings = get_settings()
    return OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)


def complete(
    messages: list[dict[str, str]], tools: list[dict[str, Any]] | None = None
) -> ChatCompletionMessage:
    """Call an OpenAI-compatible chat completion API."""
    extra: dict[str, Any] = {"tools": tools} if tools else {}
    response = get_client().chat.completions.create(
        model=get_settings().llm_model,
        messages=messages,  # type: ignore[arg-type]
        **extra,
    )
    return response.choices[0].message
