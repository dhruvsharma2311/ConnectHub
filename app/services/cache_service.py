# Once it's deployed, you can't watch it the way you watch your local terminal.
# When a user gets a 500 error, logs are how you find out what happened and when.
# thats why we need logging
import logging

from redis.exceptions import RedisError

from app.core.redis_client import redis_client


logger = logging.getLogger(__name__)

# Retrieve cached value
def get_cache(key: str):

    try:
        return redis_client.get(key)

    except RedisError:
        logger.exception("Redis cache read failed")
        return None

# Save data with expiration
def set_cache(
    key: str,
    value: str,
    ttl: int = 60
):

    try:
        redis_client.set(
            key,
            value,
            ex=ttl
        )

    except RedisError:
        logger.exception("Redis cache write failed")

# Invalidate cached data
def delete_cache(*keys: str):

    try:
        if keys:
            redis_client.delete(*keys)

    except RedisError:
        logger.exception("Redis cache deletion failed")
        
        
