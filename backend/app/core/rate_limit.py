import time
from collections import deque
from threading import Lock

from fastapi import HTTPException, Request, status

_BUCKETS: dict[str, deque[float]] = {}
_LOCK = Lock()


def rate_limit(prefix: str, max_requests: int, window_seconds: int):
    def dependency(request: Request) -> None:
        client_ip = request.client.host if request.client else "unknown"
        key = f"{prefix}:{client_ip}"
        now = time.time()

        with _LOCK:
            bucket = _BUCKETS.setdefault(key, deque())
            while bucket and now - bucket[0] > window_seconds:
                bucket.popleft()
            if len(bucket) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Try again in {window_seconds} seconds.",
                )
            bucket.append(now)

    return dependency
