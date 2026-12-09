import json
from functools import lru_cache

from redis import Redis

from app.config import get_settings

HISTORY_LIMIT = 10


@lru_cache
def get_redis() -> Redis:
    return Redis.from_url(get_settings().redis_url, decode_responses=True)


def get_history(session_id: str) -> list[dict[str, str]]:
    """Return the most recent messages of a chat session, oldest first."""
    items = get_redis().lrange(f"chat:{session_id}", -HISTORY_LIMIT, -1)
    return [json.loads(item) for item in items]


def save_turn(session_id: str, user_message: str, answer: str) -> None:
    get_redis().rpush(
        f"chat:{session_id}",
        json.dumps({"role": "user", "content": user_message}),
        json.dumps({"role": "assistant", "content": answer}),
    )
