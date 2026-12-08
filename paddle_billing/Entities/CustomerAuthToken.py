from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from paddle_billing.Entities.Entity import Entity as Entity


@dataclass
class CustomerAuthToken(Entity):
    customer_auth_token: str = field(repr=False)
    expires_at: datetime

    @staticmethod
    def from_dict(data: dict[str, Any]) -> CustomerAuthToken:
        return CustomerAuthToken(
            customer_auth_token=data["customer_auth_token"],
            expires_at=datetime.fromisoformat(data["expires_at"]),
        )
