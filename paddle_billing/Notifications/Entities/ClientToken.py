from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from paddle_billing.Notifications.Entities.Entity import Entity as Entity
from paddle_billing.Notifications.Entities.ClientTokens import ClientTokenStatus as ClientTokenStatus


@dataclass
class ClientToken(Entity):
    id: str
    status: ClientTokenStatus
    token: str = field(repr=False)
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime
    revoked_at: datetime | None

    @staticmethod
    def from_dict(data: dict[str, Any]) -> ClientToken:
        return ClientToken(
            id=data["id"],
            status=ClientTokenStatus(data["status"]),
            token=data["token"],
            name=data["name"],
            description=data.get("description"),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            revoked_at=datetime.fromisoformat(data["revoked_at"]) if data.get("revoked_at") else None,
        )
