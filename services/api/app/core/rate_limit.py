# SPDX-License-Identifier: AGPL-3.0-or-later
"""Sliding-window rate limiter for public authentication endpoints.

Protects single-instance deployments against credential stuffing and signup spam.
For multi-worker production clusters, complement with reverse-proxy (Nginx/Caddy)
or Redis-backed rate limiting.
"""

from collections import defaultdict, deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request, status

from app.core.config import get_settings


class SlidingWindowRateLimiter:
    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        now = monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many authentication attempts. Please wait a minute and try again.",
                    headers={"Retry-After": str(window_seconds)},
                )
            bucket.append(now)


auth_rate_limiter = SlidingWindowRateLimiter()


def enforce_auth_rate_limit(request: Request, action: str) -> None:
    settings = get_settings()
    if not settings.auth_rate_limit_enabled:
        return
    forwarded = request.headers.get("x-forwarded-for")
    client_ip = (
        forwarded.split(",")[0].strip()
        if forwarded
        else (request.client.host if request.client else "unknown")
    )
    auth_rate_limiter.check(
        key=f"{action}:{client_ip}",
        max_requests=settings.auth_rate_limit_max_requests,
        window_seconds=settings.auth_rate_limit_window_seconds,
    )
