from __future__ import annotations
from dataclasses import dataclass

from paddle_billing.Resources.Reports.Operations.Filters.Filter import Filter as Filter

from paddle_billing.Entities.Reports import ReportFilterName as ReportFilterName


@dataclass
class IsCustomerPresentFilter(Filter):
    value: bool

    @staticmethod
    def get_name() -> ReportFilterName:
        return ReportFilterName.IsCustomerPresent

    def get_value(self) -> bool:
        return self.value
