from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class CustomerPortalSessionSubscriptionUrl:
    id: str
    cancel_subscription: str = field(repr=False)
    update_subscription_payment_method: str = field(repr=False)
    view_subscription: str | None = field(default=None, repr=False)

    @staticmethod
    def from_dict(data: dict[str, Any]) -> CustomerPortalSessionSubscriptionUrl:
        return CustomerPortalSessionSubscriptionUrl(
            id=data["id"],
            cancel_subscription=data["cancel_subscription"],
            update_subscription_payment_method=data["update_subscription_payment_method"],
            view_subscription=data.get("view_subscription"),
        )
