import redis

from app.core.config import settings

# from_url() creates the Redis connection client.
redis_client = redis.Redis.from_url(
    settings.REDIS_URL,
    # decode_responses=True returns strings instead of bytes.
    decode_responses=True,
    # socket_connect_timeout=2 limits connection establishment time.
    socket_connect_timeout=2,
    # socket_timeout=2 limits how long a Redis operation waits for a response.
    socket_timeout=2,
    # health_check_interval=30 periodically checks connections.
    health_check_interval=30
)