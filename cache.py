"""Redis cache: the same ticket text is answered without calling the model again."""
import hashlib
import json
import os

import redis
from dotenv import load_dotenv

load_dotenv()
VERSION = "v1"  # change this when prompts change, so old answers are not reused
TTL_SECONDS = 24 * 60 * 60
_client = None


def _get_client():
    global _client
    if _client is None and os.getenv("REDIS_URL"):
        try:
            client = redis.from_url(os.environ["REDIS_URL"], socket_connect_timeout=3,
                                    decode_responses=True)
            client.ping()
            _client = client
        except (redis.RedisError, ValueError) as error:
            print("Redis cache is OFF:", error)
    return _client


def _key(text):
    normal = " ".join(text.lower().split())
    return f"ticket:{VERSION}:" + hashlib.sha256(normal.encode()).hexdigest()


def get_cached(text):
    client = _get_client()
    if not client:
        return None
    try:
        value = client.get(_key(text))
        return json.loads(value) if value else None
    except redis.RedisError as error:
        print("Cache read failed:", error)
        return None


def save_cached(text, value):
    client = _get_client()
    if not client:
        return
    try:
        client.setex(_key(text), TTL_SECONDS, json.dumps(value))
    except redis.RedisError as error:
        print("Cache write failed:", error)
