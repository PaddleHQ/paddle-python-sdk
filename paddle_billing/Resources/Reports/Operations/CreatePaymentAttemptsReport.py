from dataclasses import dataclass, field
from typing import Type

from paddle_billing.Entities.Reports import PaymentAttemptsReportType as PaymentAttemptsReportType

from paddle_billing.Resources.Reports.Operations.Filters import (
    CustomerCountryCodeFilter as CustomerCountryCodeFilter,
    IsCustomerPresentFilter as IsCustomerPresentFilter,
    IsNpaIncludedFilter as IsNpaIncludedFilter,
    IsSuccessfulFilter as IsSuccessfulFilter,
    PaymentAttemptCreatedAtFilter as PaymentAttemptCreatedAtFilter,
)

from paddle_billing.Resources.Reports.Operations.CreateReport import CreateReport as CreateReport
from paddle_billing.Resources.Reports.Operations.Filters.Filter import Filter as Filter

PaymentAttemptsReportFilter = (
    PaymentAttemptCreatedAtFilter
    | CustomerCountryCodeFilter
    | IsNpaIncludedFilter
    | IsCustomerPresentFilter
    | IsSuccessfulFilter
)


@dataclass
class CreatePaymentAttemptsReport(CreateReport[PaymentAttemptsReportType, PaymentAttemptsReportFilter]):
    type: PaymentAttemptsReportType
    filters: list[PaymentAttemptsReportFilter] = field(default_factory=list)

    @staticmethod
    def get_allowed_filters() -> tuple[Type[Filter], ...]:
        return (
            PaymentAttemptCreatedAtFilter,
            CustomerCountryCodeFilter,
            IsNpaIncludedFilter,
            IsCustomerPresentFilter,
            IsSuccessfulFilter,
        )
