# Login rate limiting with Redis.
#
# Rule: each IP address gets 5 login attempts per 60 seconds.
# Why: it slows down anyone trying to guess passwords.
# How: Redis keeps one counter per IP, and deletes it after 60 seconds.

from fastapi import HTTPException, Request
from redis.exceptions import RedisError

from app.core.redis_client import redis_client


RATE_LIMIT = 5          # attempts allowed
WINDOW_SECONDS = 60     # length of the time window


def limit_login(request: Request):
    # Identify the caller by IP address.
    # Note: behind a proxy (after deployment), configure trusted proxy
    # settings, or all users may appear to have the same IP.
    client_ip = request.client.host if request.client else "unknown"
    key = f"rate:login:{client_ip}"      # example: rate:login:127.0.0.1

    try:
        # A pipeline sends these commands together, as one transaction.
        pipe = redis_client.pipeline()

        # Create the counter at 0 with an expiry, only if it doesn't exist (nx).
        # Later attempts don't restart the 60 seconds.
        pipe.set(key, 0, ex=WINDOW_SECONDS, nx=True)

        pipe.incr(key)      # count this attempt
        pipe.ttl(key)       # seconds left before the counter is deleted

        # One result per command. "_" ignores the result of set().
        _, attempts, seconds_left = pipe.execute()

    except RedisError:
        # If Redis is down, let people log in (without a limit).
        print("Rate limit check failed")
        return

    if attempts > RATE_LIMIT:
        # 429 means "Too Many Requests".
        raise HTTPException(
            status_code=429,
            detail="Too many login attempts. Try again later.",
            headers={"Retry-After": str(max(seconds_left, 1))}
        )
