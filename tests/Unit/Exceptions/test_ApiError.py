from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pytest import mark
from requests import Response

from paddle_billing.Exceptions.ApiError import ApiError


def _make_response(headers: dict[str, str] | None = None) -> Response:
    response = Response()
    response.status_code = 429
    if headers:
        response.headers.update(headers)
    return response


class TestApiError:
    @mark.parametrize(
        "headers, expected_retry_after",
        [
            ({}, None),
            ({"Retry-After": ""}, None),
            ({"Retry-After": "   "}, None),
            ({"Retry-After": "0"}, 0),
            ({"Retry-After": "42"}, 42),
            ({"Retry-After": "not-a-number"}, None),
            ({"Retry-After": "12.5"}, None),
        ],
        ids=[
            "missing header",
            "empty header",
            "whitespace header",
            "zero seconds",
            "integer seconds",
            "non-numeric header",
            "float header",
        ],
    )
    def test_retry_after_parsing(self, headers, expected_retry_after):
        response = _make_response(headers)
        error = ApiError(response, "request_error", "too_many_requests", "Too many requests", "https://example.com")

        assert isinstance(error, ApiError)
        assert error.retry_after == expected_retry_after

    def test_retry_after_http_date_in_future(self):
        future = datetime.now(timezone.utc) + timedelta(seconds=120)
        response = _make_response({"Retry-After": format_datetime(future, usegmt=True)})

        error = ApiError(response, "request_error", "too_many_requests", "Too many requests", "https://example.com")

        assert isinstance(error, ApiError)
        assert error.retry_after is not None
        assert 115 <= error.retry_after <= 120

    def test_retry_after_http_date_in_past(self):
        past = datetime.now(timezone.utc) - timedelta(seconds=60)
        response = _make_response({"Retry-After": format_datetime(past, usegmt=True)})

        error = ApiError(response, "request_error", "too_many_requests", "Too many requests", "https://example.com")

        assert isinstance(error, ApiError)
        assert error.retry_after == 0
