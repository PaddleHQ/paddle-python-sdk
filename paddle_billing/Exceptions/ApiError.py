from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from paddle_billing.Exceptions.FieldError import FieldError as FieldError

from requests import HTTPError, Response


class ApiError(HTTPError):
    def __init__(self, response: Response, error_type: str, error_code: str, detail: str, docs_url: str, *field_errors):
        super().__init__(detail, response=response)
        self.error_type = error_type
        self.error_code = error_code
        self.detail = detail
        self.docs_url = docs_url
        self.field_errors = field_errors
        self.retry_after = self._parse_retry_after(response.headers.get("Retry-After"))

    @staticmethod
    def _parse_retry_after(retry_after: str | None) -> int | None:
        if not retry_after:
            return None

        try:
            return int(retry_after)
        except ValueError:
            pass

        try:
            retry_at = parsedate_to_datetime(retry_after)
        except (TypeError, ValueError):
            return None

        if retry_at.tzinfo is None:
            retry_at = retry_at.replace(tzinfo=timezone.utc)

        return max(0, int((retry_at - datetime.now(timezone.utc)).total_seconds()))

    def __repr__(self):
        return (
            f"ApiError(error_type='{self.error_type}', error_code='{self.error_code}', detail='{self.detail}', "
            f"docs_url='{self.docs_url}', field_errors={self.field_errors})"
        )

    @classmethod
    def from_error_data(cls, response: Response, error):
        field_errors = [FieldError(fe["field"], fe["message"]) for fe in error.get("errors", [])]
        return cls(response, error["type"], error["code"], error["detail"], error["documentation_url"], *field_errors)
