"""Where signed-in readers' sessions are kept: a Redis of their own."""
import os

import redis


sessions = redis.Redis.from_url(os.environ["SESSION_REDIS_URL"], ssl_cert_reqs=None)


def keep_session(key, values):
    # Keep a reader's session.
    sessions.hmset(f"session:{key}", values)
