import time
from typing import Any

import httpx

MAX_ATTEMPTS = 3


def is_retryable(status_code: int) -> bool:
    """Return True if a request with this status code is worth retrying."""
    # 429 Too Many Requests,
    # #500 Internal Server Error,
    # #502 Bad Gateway,
    # #503 Service Unavailable,
    # #504 Gateway Timeout
    #  -> Temporary server errors that may succeed if retried.
    return status_code in {408, 429, 500, 502, 503, 504}  # 408 Request Timeout


def get_json(url: str) -> dict[str, Any]:
    """Fetch JSON data from a URL with retry logic."""
    for attempt in range(MAX_ATTEMPTS):
        try:
            response = httpx.get(url)
            response.raise_for_status()
            data: dict[str, Any] = (
                response.json()
            )  # label telling data should be a dictionary with string keys
            return data
        except httpx.HTTPError as e:
            if isinstance(e, httpx.HTTPStatusError) and not is_retryable(e.response.status_code):
                # Non-retryable error, will not retry
                raise
            if attempt >= MAX_ATTEMPTS - 1:
                raise
            time.sleep(2**attempt)  # Exponential backoff
    raise RuntimeError("Unreachable: the loop alwasy return or raises")
