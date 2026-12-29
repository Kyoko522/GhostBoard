from ghostboard.parse import Posting, parse_greenhouse, parse_lever


def test_parse_greenhouse() -> None:
    data = {
        "jobs": [
            {
                "id": 123,
                "title": "Engineer",
                "location": {"name": "Chicago, IL"},
                "absolute_url": "https://example.com/123",
            }
        ]
    }
    assert parse_greenhouse(data) == [
        Posting("123", "Engineer", "Chicago, IL", "https://example.com/123")
    ]


def test_parse_lever() -> None:
    data = [
        {
            "id": "abc-123",
            "text": "Engineer",
            "categories": {"location": "Chicago, IL"},
            "hostedUrl": "https://example.com/abc-123",
        }
    ]
    assert parse_lever(data) == [
        Posting("abc-123", "Engineer", "Chicago, IL", "https://example.com/abc-123")
    ]


def test_parse_lever_without_location() -> None:
    data = [{"id": "abc", "text": "Engineer", "categories": {}, "hostedUrl": "https://example.com"}]
    assert parse_lever(data)[0].location is None
