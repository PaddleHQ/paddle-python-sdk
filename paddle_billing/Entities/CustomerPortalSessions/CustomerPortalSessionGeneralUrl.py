from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class CustomerPortalSessionGeneralUrl:
    overview: str = field(repr=False)

    @staticmethod
    def from_dict(data: dict[str, Any]) -> CustomerPortalSessionGeneralUrl:
        return CustomerPortalSessionGeneralUrl(
            overview=data["overview"],
        )
