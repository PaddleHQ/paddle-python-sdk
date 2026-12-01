from __future__ import annotations
from dataclasses import dataclass

from paddle_billing.Entities.DateTime import DateTime as DateTime

from paddle_billing.Entities.Reports import ReportFilterOperator as ReportFilterOperator

from paddle_billing.Resources.Reports.Operations.Filters.Filter import Filter as Filter

from paddle_billing.Entities.Reports import ReportFilterName as ReportFilterName


@dataclass
class PaymentAttemptCreatedAtFilter(Filter):
    operator: ReportFilterOperator
    value: DateTime

    @staticmethod
    def get_name() -> ReportFilterName:
        return ReportFilterName.PaymentAttemptCreatedAt

    def get_operator(self) -> ReportFilterOperator | None:
        return self.operator

    def get_value(self) -> str:
        return self.value.format()

    @staticmethod
    def gte(value: DateTime) -> PaymentAttemptCreatedAtFilter:
        return PaymentAttemptCreatedAtFilter(value=value, operator=ReportFilterOperator.Gte)

    @staticmethod
    def lt(value: DateTime) -> PaymentAttemptCreatedAtFilter:
        return PaymentAttemptCreatedAtFilter(value=value, operator=ReportFilterOperator.Lt)
