from json import loads
from pytest import mark, raises
from urllib.parse import unquote

from paddle_billing.Entities.Collections import ReportCollection
from paddle_billing.Entities.Report import Report
from paddle_billing.Entities.ReportCSV import ReportCSV
from paddle_billing.Entities.Reports import (
    AdjustmentsReportType,
    BalanceMovementType,
    BalanceReportType,
    CheckoutsReportType,
    DiscountsReportType,
    PaymentAttemptsReportType,
    PayoutReconciliationReportType,
    ProductsPricesReportType,
    SubscriptionScheduledChangeActionFilterValue,
    SubscriptionStatusFilterValue,
    SubscriptionsReportType,
    ReportFilter,
    ReportFilterName,
    ReportFilterOperator,
    ReportStatus,
    ReportType,
    TransactionsReportType,
)

from paddle_billing.Entities.DateTime import DateTime

from paddle_billing.Resources.Reports.Operations.Filters import (
    AdjustmentActionFilter,
    AdjustmentStatusFilter,
    BalanceMovementDateFilter,
    BalanceMovementTypeFilter,
    CheckoutCreatedAtFilter,
    CollectionModeFilter,
    CurrencyCodeFilter,
    CustomerCountryCodeFilter,
    DiscountStatusFilter,
    DiscountTypeFilter,
    IsCustomerPresentFilter,
    IsNpaIncludedFilter,
    IsSuccessfulFilter,
    PaymentAttemptCreatedAtFilter,
    PriceStatusFilter,
    PriceTypeFilter,
    PriceUpdatedAtFilter,
    ProductStatusFilter,
    ProductTypeFilter,
    ProductUpdatedAtFilter,
    SubscriptionCreatedAtFilter,
    SubscriptionScheduledChangeActionFilter,
    SubscriptionStatusFilter,
    RemittanceReferenceFilter,
    TransactionOriginFilter,
    TransactionStatusFilter,
    TransactionUpdatedAtFilter,
    UpdatedAtFilter,
)

from paddle_billing.Entities.Shared import (
    AdjustmentStatus,
    Action,
    CatalogType,
    CollectionMode,
    CountryCode,
    CurrencyCode,
    TransactionOrigin,
    TransactionStatus,
    Status,
)

from paddle_billing.Exceptions.SdkExceptions.InvalidArgumentException import InvalidArgumentException

from paddle_billing.Entities.Discounts import (
    DiscountStatus,
    DiscountType,
)

from paddle_billing.Resources.Reports.Operations import (
    CreateAdjustmentsReport,
    CreateBalanceReport,
    CreateCheckoutsReport,
    CreateDiscountsReport,
    CreatePaymentAttemptsReport,
    CreatePayoutReconciliationReport,
    CreateProductsAndPricesReport,
    CreateSubscriptionsReport,
    CreateTransactionsReport,
    ListReports,
)

from paddle_billing.Resources.Shared.Operations import Pager

from tests.Utils.ReadsFixture import ReadsFixtures


class TestReportsClient:
    @mark.parametrize(
        "operation, expected_request_body, expected_report_type",
        [
            (
                CreateTransactionsReport(type=TransactionsReportType.TransactionLineItems),
                ReadsFixtures.read_raw_json_fixture("request/create_transaction_basic"),
                TransactionsReportType,
            ),
            (
                CreateTransactionsReport(
                    type=TransactionsReportType.Transactions,
                    filters=[
                        CollectionModeFilter([CollectionMode.Automatic]),
                        CurrencyCodeFilter([CurrencyCode.USD]),
                        TransactionOriginFilter([TransactionOrigin.SubscriptionCharge]),
                        TransactionStatusFilter([TransactionStatus.Completed]),
                        UpdatedAtFilter.gte(DateTime("2023-12-30")),
                        UpdatedAtFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                    ],
                ),
                ReadsFixtures.read_raw_json_fixture("request/create_transaction_full"),
                TransactionsReportType,
            ),
            (
                CreateAdjustmentsReport(type=AdjustmentsReportType.AdjustmentLineItems),
                ReadsFixtures.read_raw_json_fixture("request/create_adjustment_basic"),
                AdjustmentsReportType,
            ),
            (
                CreateAdjustmentsReport(
                    type=AdjustmentsReportType.Adjustments,
                    filters=[
                        AdjustmentActionFilter([Action.Chargeback]),
                        AdjustmentStatusFilter([AdjustmentStatus.Approved]),
                        CurrencyCodeFilter([CurrencyCode.USD]),
                        UpdatedAtFilter.gte(DateTime("2023-12-30")),
                        UpdatedAtFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                    ],
                ),
                ReadsFixtures.read_raw_json_fixture("request/create_adjustment_full"),
                AdjustmentsReportType,
            ),
            (
                CreateDiscountsReport(
                    type=DiscountsReportType.Discounts,
                    filters=[
                        DiscountStatusFilter([DiscountStatus.Active]),
                        DiscountTypeFilter([DiscountType.Flat]),
                        UpdatedAtFilter.gte(DateTime("2023-12-30")),
                        UpdatedAtFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                    ],
                ),
                ReadsFixtures.read_raw_json_fixture("request/create_discount_full"),
                DiscountsReportType,
            ),
            (
                CreateProductsAndPricesReport(
                    type=ProductsPricesReportType.ProductsPrices,
                    filters=[
                        ProductStatusFilter([Status.Active]),
                        ProductTypeFilter([CatalogType.Standard, CatalogType.Custom]),
                        ProductUpdatedAtFilter.gte(DateTime("2023-12-30")),
                        ProductUpdatedAtFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                        PriceStatusFilter([Status.Active]),
                        PriceTypeFilter([CatalogType.Standard, CatalogType.Custom]),
                        PriceUpdatedAtFilter.gte(DateTime("2023-12-30")),
                        PriceUpdatedAtFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                    ],
                ),
                ReadsFixtures.read_raw_json_fixture("request/create_products_prices_full"),
                ProductsPricesReportType,
            ),
            (
                CreateBalanceReport(
                    type=BalanceReportType.Balance,
                    filters=[
                        UpdatedAtFilter.gte(DateTime("2023-12-30")),
                        UpdatedAtFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                    ],
                ),
                ReadsFixtures.read_raw_json_fixture("request/create_balance_full"),
                BalanceReportType,
            ),
            (
                CreatePayoutReconciliationReport(type=PayoutReconciliationReportType.PayoutReconciliation),
                ReadsFixtures.read_raw_json_fixture("request/create_payout_reconciliation_basic"),
                PayoutReconciliationReportType,
            ),
            (
                CreatePayoutReconciliationReport(
                    type=PayoutReconciliationReportType.PayoutReconciliation,
                    filters=[
                        RemittanceReferenceFilter(["some-reference"]),
                        TransactionUpdatedAtFilter.gte(DateTime("2023-12-30")),
                        TransactionUpdatedAtFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                    ],
                ),
                ReadsFixtures.read_raw_json_fixture("request/create_payout_reconciliation_full"),
                PayoutReconciliationReportType,
            ),
            (
                CreateCheckoutsReport(type=CheckoutsReportType.Checkouts),
                ReadsFixtures.read_raw_json_fixture("request/create_checkouts_basic"),
                CheckoutsReportType,
            ),
            (
                CreateCheckoutsReport(
                    type=CheckoutsReportType.Checkouts,
                    filters=[
                        CheckoutCreatedAtFilter.gte(DateTime("2023-12-30")),
                        CheckoutCreatedAtFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                        CustomerCountryCodeFilter([CountryCode.US, CountryCode.GB]),
                    ],
                ),
                ReadsFixtures.read_raw_json_fixture("request/create_checkouts_full"),
                CheckoutsReportType,
            ),
            (
                CreatePaymentAttemptsReport(type=PaymentAttemptsReportType.PaymentAttempts),
                ReadsFixtures.read_raw_json_fixture("request/create_payment_attempts_basic"),
                PaymentAttemptsReportType,
            ),
            (
                CreatePaymentAttemptsReport(
                    type=PaymentAttemptsReportType.PaymentAttempts,
                    filters=[
                        PaymentAttemptCreatedAtFilter.gte(DateTime("2023-12-30")),
                        PaymentAttemptCreatedAtFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                        CustomerCountryCodeFilter([CountryCode.US, CountryCode.GB]),
                        IsNpaIncludedFilter(True),
                        IsCustomerPresentFilter(False),
                        IsSuccessfulFilter(True),
                    ],
                ),
                ReadsFixtures.read_raw_json_fixture("request/create_payment_attempts_full"),
                PaymentAttemptsReportType,
            ),
            (
                CreateSubscriptionsReport(type=SubscriptionsReportType.Subscriptions),
                ReadsFixtures.read_raw_json_fixture("request/create_subscriptions_basic"),
                SubscriptionsReportType,
            ),
            (
                CreateSubscriptionsReport(
                    type=SubscriptionsReportType.Subscriptions,
                    filters=[
                        SubscriptionStatusFilter(
                            [SubscriptionStatusFilterValue.Active, SubscriptionStatusFilterValue.PastDue]
                        ),
                        SubscriptionCreatedAtFilter.gte(DateTime("2023-12-30")),
                        SubscriptionCreatedAtFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                        CustomerCountryCodeFilter([CountryCode.US, CountryCode.GB]),
                        SubscriptionScheduledChangeActionFilter(
                            [
                                SubscriptionScheduledChangeActionFilterValue.Cancel,
                                SubscriptionScheduledChangeActionFilterValue.NoChange,
                            ]
                        ),
                    ],
                ),
                ReadsFixtures.read_raw_json_fixture("request/create_subscriptions_full"),
                SubscriptionsReportType,
            ),
            (
                CreatePayoutReconciliationReport(
                    type=PayoutReconciliationReportType.PayoutReconciliation,
                    filters=[
                        BalanceMovementTypeFilter(
                            [
                                BalanceMovementType.Sale,
                                BalanceMovementType.Chargeback,
                                BalanceMovementType.Credit,
                            ]
                        ),
                        BalanceMovementDateFilter.gte(DateTime("2023-12-30")),
                        BalanceMovementDateFilter.lt(DateTime("2024-12-30T12:30:01.123456Z")),
                    ],
                ),
                ReadsFixtures.read_raw_json_fixture("request/create_payout_reconciliation_balance_movement"),
                PayoutReconciliationReportType,
            ),
        ],
        ids=[
            "Create transaction report with basic data",
            "Create transaction report with filters",
            "Create adjustment report with basic data",
            "Create adjustment report with filters",
            "Create discount report with filters",
            "Create products and prices report with filters",
            "Create balance report with filters",
            "Create payout reconciliation report with basic data",
            "Create payout reconciliation report with filters",
            "Create checkouts report with basic data",
            "Create checkouts report with filters",
            "Create payment attempts report with basic data",
            "Create payment attempts report with filters",
            "Create subscriptions report with basic data",
            "Create subscriptions report with filters",
            "Create payout reconciliation report with balance movement filters",
        ],
    )
    def test_create_report_uses_expected_payload(
        self,
        test_client,
        mock_requests,
        operation,
        expected_request_body,
        expected_report_type,
    ):
        expected_response_body = ReadsFixtures.read_raw_json_fixture("response/full_entity")
        expected_url = f"{test_client.base_url}/reports"

        mock_requests.post(
            expected_url,
            status_code=200,
            text=expected_response_body,
        )

        assert isinstance(operation.type, expected_report_type)

        response = test_client.client.reports.create(operation)
        response_json = test_client.client.reports.response.json()
        request_json = test_client.client.payload
        last_request = mock_requests.last_request

        assert isinstance(response, Report)
        assert last_request is not None
        assert last_request.method == "POST"
        assert test_client.client.status_code == 200
        assert (
            unquote(last_request.url) == expected_url
        ), "The URL does not match the expected URL, verify the query string is correct"
        assert loads(request_json) == loads(
            expected_request_body
        ), "The request JSON doesn't match the expected fixture JSON"
        assert response_json == loads(
            str(expected_response_body)
        ), "The response JSON doesn't match the expected fixture JSON"

    def test_create_payment_attempts_report_validates_allowed_filters(self):
        with raises(InvalidArgumentException) as exception_info:
            CreatePaymentAttemptsReport(
                type=PaymentAttemptsReportType.PaymentAttempts,
                filters=[CheckoutCreatedAtFilter.gte(DateTime("2023-12-30"))],
            )

        assert (
            str(exception_info.value)
            == "Expected 'filters' to only contain types 'PaymentAttemptCreatedAtFilter', 'CustomerCountryCodeFilter', 'IsNpaIncludedFilter', 'IsCustomerPresentFilter', 'IsSuccessfulFilter' ('CheckoutCreatedAtFilter' given)"
        )

    def test_create_report_validates_allowed_filters(self):
        with raises(InvalidArgumentException) as exception_info:
            CreateTransactionsReport(
                type=TransactionsReportType.Transactions,
                filters=[
                    AdjustmentActionFilter([Action.Chargeback]),
                    PriceUpdatedAtFilter.gte("2023-12-30"),
                ],
            )

        assert (
            str(exception_info.value)
            == "Expected 'filters' to only contain types 'CollectionModeFilter', 'CurrencyCodeFilter', 'TransactionOriginFilter', 'TransactionStatusFilter', 'UpdatedAtFilter' ('AdjustmentActionFilter', 'PriceUpdatedAtFilter' given)"
        )

    @mark.parametrize(
        "operation, expected_response_status, expected_response_body, expected_url",
        [
            (
                ListReports(),
                200,
                ReadsFixtures.read_raw_json_fixture("response/list_default"),
                "/reports",
            ),
            (
                ListReports(Pager()),
                200,
                ReadsFixtures.read_raw_json_fixture("response/list_default"),
                "/reports?order_by=id[asc]&per_page=50",
            ),
            (
                ListReports(Pager(after="rep_01hhq4c3b03g3x2kpkj8aecjv6")),
                200,
                ReadsFixtures.read_raw_json_fixture("response/list_default"),
                "/reports?after=rep_01hhq4c3b03g3x2kpkj8aecjv6&order_by=id[asc]&per_page=50",
            ),
            (
                ListReports(statuses=[ReportStatus.Ready]),
                200,
                ReadsFixtures.read_raw_json_fixture("response/list_default"),
                "/reports?status=ready",
            ),
        ],
        ids=[
            "List reports without pagination",
            "List reports with default pagination",
            "List paginated reports after specified report id",
            "List reports filtered by status",
        ],
    )
    def test_list_reports_returns_expected_response(
        self,
        test_client,
        mock_requests,
        operation,
        expected_response_status,
        expected_response_body,
        expected_url,
    ):
        expected_url = f"{test_client.base_url}{expected_url}"
        mock_requests.get(expected_url, status_code=expected_response_status)

        response = test_client.client.reports.list(operation)
        last_request = mock_requests.last_request

        assert isinstance(response, ReportCollection)
        assert last_request is not None
        assert last_request.method == "GET"
        assert test_client.client.status_code == expected_response_status
        assert (
            unquote(last_request.url) == expected_url
        ), "The URL does not match the expected URL, verify the query string is correct"

    @mark.parametrize(
        "report_id, expected_response_status, expected_response_body, expected_url",
        [
            (
                "rep_01hhq4c3b03g3x2kpkj8aecjv6",
                200,
                ReadsFixtures.read_raw_json_fixture("response/full_entity"),
                "/reports/rep_01hhq4c3b03g3x2kpkj8aecjv6",
            )
        ],
        ids=["Get a report by its id"],
    )
    def test_get_report_returns_expected_response(
        self,
        test_client,
        mock_requests,
        report_id,
        expected_response_status,
        expected_response_body,
        expected_url,
    ):
        expected_url = f"{test_client.base_url}{expected_url}"
        mock_requests.get(expected_url, status_code=expected_response_status, text=expected_response_body)

        response = test_client.client.reports.get(report_id)
        response_json = test_client.client.reports.response.json()
        last_request = mock_requests.last_request

        assert isinstance(response, Report)

        assert len(response.filters) == 1

        filter = response.filters[0]

        assert isinstance(filter, ReportFilter)
        assert filter.name == ReportFilterName.UpdatedAt
        assert filter.operator == ReportFilterOperator.Lt
        assert filter.value == "2023-12-30"

        assert last_request is not None
        assert last_request.method == "GET"
        assert test_client.client.status_code == expected_response_status
        assert (
            unquote(last_request.url) == expected_url
        ), "The URL does not match the expected URL, verify the query string is correct"
        assert response_json == loads(
            str(expected_response_body)
        ), "The response JSON generated by ResponseParser() doesn't match the expected fixture JSON"

    @mark.parametrize(
        "report_id, expected_response_status, expected_response_body, expected_url",
        [
            (
                "rep_01hhq4c3b03g3x2kpkj8aecjv6",
                200,
                ReadsFixtures.read_raw_json_fixture("response/report_csv_entity"),
                "/reports/rep_01hhq4c3b03g3x2kpkj8aecjv6/download-url",
            )
        ],
        ids=["Get a report csv by its id"],
    )
    def test_get_report_csv_returns_expected_response(
        self,
        test_client,
        mock_requests,
        report_id,
        expected_response_status,
        expected_response_body,
        expected_url,
    ):
        expected_url = f"{test_client.base_url}{expected_url}"
        mock_requests.get(expected_url, status_code=expected_response_status, text=expected_response_body)

        response = test_client.client.reports.get_report_csv(report_id)
        response_json = test_client.client.reports.response.json()
        last_request = mock_requests.last_request

        assert isinstance(response, ReportCSV)
        assert last_request is not None
        assert last_request.method == "GET"
        assert test_client.client.status_code == expected_response_status
        assert (
            unquote(last_request.url) == expected_url
        ), "The URL does not match the expected URL, verify the query string is correct"
        assert response_json == loads(
            str(expected_response_body)
        ), "The response JSON generated by ResponseParser() doesn't match the expected fixture JSON"

    def test_list_reports_parses_payment_attempts_report(self, test_client, mock_requests):
        expected_url = f"{test_client.base_url}/reports"
        mock_requests.get(
            expected_url, status_code=200, text=ReadsFixtures.read_raw_json_fixture("response/list_payment_attempts")
        )

        response = test_client.client.reports.list()

        report = next(iter(response))

        assert report.type == ReportType.PaymentAttempts
        assert [filter.name for filter in report.filters] == [
            ReportFilterName.PaymentAttemptCreatedAt,
            ReportFilterName.CustomerCountryCode,
            ReportFilterName.IsSuccessful,
        ]
        assert report.filters[2].value is True

    def test_get_payment_attempts_report_parses_boolean_filter_value(self, test_client, mock_requests):
        expected_url = f"{test_client.base_url}/reports/rep_01hhq4c3b03g3x2kpkj8aecjv6"
        mock_requests.get(
            expected_url,
            status_code=200,
            text=ReadsFixtures.read_raw_json_fixture("response/payment_attempts_entity"),
        )

        response = test_client.client.reports.get("rep_01hhq4c3b03g3x2kpkj8aecjv6")

        assert response.type == ReportType.PaymentAttempts
        assert response.filters[2].name == ReportFilterName.IsSuccessful
        assert response.filters[2].operator is None
        assert response.filters[2].value is True
