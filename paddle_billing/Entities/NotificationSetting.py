from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any

from paddle_billing.Entities.Entity import Entity as Entity
from paddle_billing.Entities.EventType import EventType as EventType
from paddle_billing.Entities.NotificationSettings import (
    NotificationSettingType as NotificationSettingType,
    NotificationSettingTrafficSource as NotificationSettingTrafficSource,
)


@dataclass
class NotificationSetting(Entity):
    id: str
    description: str
    type: NotificationSettingType
    destination: str
    active: bool
    api_version: int
    include_sensitive_fields: bool
    subscribed_events: list[EventType]
    endpoint_secret_key: str = field(repr=False)
    traffic_source: NotificationSettingTrafficSource

    @staticmethod
    def from_dict(data: dict[str, Any]) -> NotificationSetting:
        return NotificationSetting(
            id=data["id"],
            description=data["description"],
            type=NotificationSettingType(data["type"]),
            destination=data["destination"],
            active=data["active"],
            api_version=data["api_version"],
            include_sensitive_fields=data["include_sensitive_fields"],
            subscribed_events=[EventType.from_dict(event) for event in data.get("subscribed_events", [])],
            endpoint_secret_key=data["endpoint_secret_key"],
            traffic_source=NotificationSettingTrafficSource(data["traffic_source"]),
        )
