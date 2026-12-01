from __future__ import annotations
from dataclasses import dataclass

from paddle_billing.Resources.Reports.Operations.Filters.Filter import Filter as Filter

from paddle_billing.Entities.Reports import ReportFilterName as ReportFilterName


@dataclass
class IsNpaIncludedFilter(Filter):
    value: bool

    @staticmethod
    def get_name() -> ReportFilterName:
        return ReportFilterName.IsNpaIncluded

    def get_value(self) -> bool:
        return self.value
