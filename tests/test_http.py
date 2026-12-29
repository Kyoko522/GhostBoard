import httpx
import pytest

from ghostboard.http import get_json, is_retryable


@pytest.mark.parametrize(
    ("status_code", "expected"),
    [(404, False), (429, True), (503, True)],
)
def test_is_retryable(status_code: int, expected: bool) -> None:
    assert is_retryable(status_code) is expected


def make_response(status_code: int) -> httpx.Response:
    """Create a mock httpx.Response object with the given status code."""
    request = httpx.Request("GET", "https://example.com")
    response = httpx.Response(status_code=status_code, request=request, json={"jobs": []})
    return response


def test_get_json_returns_data(monkeypatch: pytest.MonkeyPatch) -> None:
    replies = [make_response(200)]
    monkeypatch.setattr("httpx.get", lambda url: replies.pop(0))
    monkeypatch.setattr("time.sleep", lambda seconds: None)  # Avoid actual sleep during tests

    assert get_json("https://example.com") == {
        "jobs": []
    }  # Assuming the mock response returns an empty dict


# test if the retry fuction actually works did it try again after a 503 status was recieved
def test_get_json_retries_on_retryable_error(monkeypatch: pytest.MonkeyPatch) -> None:
    replies = [make_response(503), make_response(200)]
    monkeypatch.setattr("httpx.get", lambda url: replies.pop(0))
    monkeypatch.setattr("time.sleep", lambda seconds: None)  # Avoid actual sleep during tests

    assert get_json("https://example.com") == {
        "jobs": []
    }  # Assuming the mock response returns an empty dict


def test_get_json_does_not_retry_404(monkeypatch: pytest.MonkeyPatch) -> None:
    replies = [make_response(404), make_response(200)]
    monkeypatch.setattr("httpx.get", lambda url: replies.pop(0))
    monkeypatch.setattr("time.sleep", lambda seconds: None)  # Avoid actual sleep during tests

    with pytest.raises(httpx.HTTPStatusError):
        get_json("https://example.com")


def test_get_json_raises_after_max_attempts(monkeypatch: pytest.MonkeyPatch) -> None:
    replies = [make_response(503), make_response(503), make_response(503)]
    monkeypatch.setattr("httpx.get", lambda url: replies.pop(0))
    monkeypatch.setattr("time.sleep", lambda seconds: None)  # Avoid actual sleep during tests

    with pytest.raises(httpx.HTTPStatusError):
        get_json("https://example.com")

    assert replies == []  # Ensure all replies were consumed
