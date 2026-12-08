# Paddle Python SDK Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Check our main [developer changelog](https://developer.paddle.com/?utm_source=dx&utm_medium=paddle-python-sdk) for information about changes to the Paddle Billing platform, the Paddle API, and other developer tools.

## Unreleased

### Fixed

- The response debug log now redacts the notification setting `endpoint_secret_key`
- The response debug log now also redacts the API key `key` returned when a key is created, client token `token`, `customer_auth_token`, and the `token` in customer portal session URLs
- Secrets are now also hidden from the string representation (`repr()` and `str()`) of entities: the notification setting `endpoint_secret_key`, client token `token`, `customer_auth_token`, the API key `key`, and the tokenised customer portal and subscription management URLs. The values are still available on the attributes

## 1.20.0 - 2026-12-01

### Added

- Added support for the `payment_attempts` report type
  - `CreatePaymentAttemptsReport` operation with `PaymentAttemptsReportType`
  - `PaymentAttemptCreatedAtFilter` (`gte` and `lt`), `CustomerCountryCodeFilter`, `IsNpaIncludedFilter`, `IsCustomerPresentFilter` and `IsSuccessfulFilter` filters
  - `payment_attempts` in `ReportType` and the new filter names in `ReportFilterName`, for both API and notification entities
  - `ReportFilter.value` is typed to accept boolean values, as returned by the new boolean filters

## 1.19.1 - 2026-11-27

### Fixed

- `ListProducts` now sends `product_ids` as the `id` filter. Previously it was accepted but never sent, so all products were returned. It is merged with `ids`, with duplicates removed

### Deprecated

- `ListProducts` `product_ids` is deprecated, use `ids` instead

## 1.19.0 - 2026-11-24

### Added

- Added support for API keys. See [related changelog](https://developer.paddle.com/changelog/2026/api-keys-read-and-rotate-api?utm_source=dx&utm_medium=paddle-python-sdk)
  - `Client.api_keys.list`
  - `Client.api_keys.get`
- Added support for API key rotation. See [related changelog](https://developer.paddle.com/changelog/2026/api-keys-read-and-rotate-api?utm_source=dx&utm_medium=paddle-python-sdk). The rotation methods act on the API key the client is authenticated with, as a key can only manage its own rotations. To rotate another key, create a client with that key's secret. The full `new_key` is only returned on create, so store it securely
  - `Client.api_keys.create_rotation_for_current_key`
  - `Client.api_keys.list_rotations_for_current_key`
  - `Client.api_keys.get_rotation_for_current_key`
- Added `api_key.read` to `ApiKeyPermission`
- Added `api_key_rotation.created` and `api_key_rotation.updated` events, including simulation payload support
- Added a `py.typed` marker, so mypy and pyright check your code against the SDK's type annotations
- Added `BodyRequest`, `ContentRequest` and `DataRequest` protocols to `paddle_billing.Notifications.Requests`, for typing your own webhook request objects

### Changed

- `UpdateCheckoutUrl` now requires `default_url` as a non-null `str`. The API no longer accepts `None` or a missing `default_url` when updating the checkout URL, so a default checkout URL can be changed but not cleared
- `Verifier.verify()` logs expected rejections at `WARNING` instead of `CRITICAL`: a missing `Paddle-Signature` header, or a timestamp outside the allowed variance or in the future. If you alert on `CRITICAL` records from the `paddle_billing` logger, update the alert
- mypy now checks code that uses the SDK against its annotations, where before it treated the SDK as untyped, so upgrading may report new errors. For example, `client.customers.response` is `Response | None`, and fields the API can return as `null` include `None` in their type, such as `PaymentMethod.card: Card | None`. Under `mypy --strict`, a bare `CreateReport` annotation needs type arguments, such as `CreateReport[Any, Any]`. Pyright already read the SDK's annotations
- `Verifier.verify()` and `NotificationEvent.from_request()` take `Request | BodyRequest | ContentRequest | DataRequest`, so Django, Flask, httpx and requests request objects pass type checkers

### Fixed

- Cloudflare 520–524 errors are now retried with backoff for idempotent methods such as `GET`, like other transient errors
- `DateTime` now converts timezone-aware values to UTC instead of dropping their offset. For example, `12:00:00+02:00` was previously sent as `12:00:00Z`, two hours late. Naive values are still treated as UTC
- `GET` and `DELETE` requests that exhaust their retries on a 429 or 5xx now raise the error from the last response instead of `requests.exceptions.RetryError`: `ApiError` (with `retry_after` from any `Retry-After` header), or `requests.HTTPError` for a Cloudflare error page with no JSON body. If you catch `RetryError`, catch `ApiError` or `requests.RequestException` instead
- `Verifier(maximum_variance=None)` no longer raises a `TypeError` on `verify()`. `None` skips the time drift check, like `0`
- `Verifier.verify()` and `NotificationEvent.from_request()` skip a `body`, `content` or `data` attribute that is `None` and read the next one, instead of raising `AttributeError`
- `NotificationPayout.from_dict()` no longer raises `TypeError: 'module' object is not callable`
- Importing `paddle_billing.Notifications.Events.PaymentMethodDeleted` no longer raises an `ImportError`

## 1.18.0 - 2026-11-05

### Added

- Added `Client.metrics.explore` to run a metrics explore query. It returns a `MetricsExplore` with the result fields at the top level (`entity`, `interval`, `currency_code`, `starts_at`, `ends_at`, `updated_at`, `fields` and `series`) and `pagination`
  - `pagination` is a `MetricsExplorePagination` with `per_page`, `next`, `has_more`, `estimated_total` and `after`
  - `after` is the cursor for the next page, parsed from `next`. It is `None` once `has_more` is false. Pass it to `explore` to fetch the next page
- Added the `ExploreMetrics` operation for `Client.metrics.explore`

### Deprecated

- `Client.metrics.run_explore_query` is deprecated, use `Client.metrics.explore` instead. It still returns `MetricsExploreResponse`, with the result under `data`
- `RunExploreMetricsQuery` is deprecated, use `ExploreMetrics` instead. Both can be passed to `Client.metrics.explore`

## 1.17.0 - 2026-11-04

### Added

- Added support for account settings. See [related changelog](https://developer.paddle.com/changelog/2026/account-settings-api?utm_source=dx&utm_medium=paddle-python-sdk)
  - `Client.account.get`
  - `Client.account.update`
  - `Client.api_root.get`
  - `Client.settings.get_balance_currency`
  - `Client.settings.update_balance_currency`
  - `Client.settings.get_checkout_features`
  - `Client.settings.update_checkout_features`
  - `Client.settings.get_checkout_payment_method_settings`
  - `Client.settings.update_checkout_payment_method_settings`
  - `Client.settings.get_checkout_recovery`
  - `Client.settings.update_checkout_recovery`
  - `Client.settings.get_checkout_styles_overlay`
  - `Client.settings.update_checkout_styles_overlay`
  - `Client.settings.get_checkout_url`
  - `Client.settings.update_checkout_url`
  - `Client.settings.get_currency_conversions`
  - `Client.settings.update_currency_conversions`
  - `Client.settings.get_statement_descriptor_settings`
  - `Client.settings.update_statement_descriptor_settings`
  - `Client.settings.get_tax_settings`
  - `Client.settings.update_tax_settings`
- Added `account.read`, `account.write`, `balance_currency.read`, `balance_currency.write`, `checkout_settings.read`, `checkout_settings.write`, `currency_conversion.read`, `currency_conversion.write`, `statement_descriptor.read`, `statement_descriptor.write`, `tax_settings.read`, and `tax_settings.write` to `ApiKeyPermission` (permissions on `api_key.*` events)
- Added `billing_cycle_interval` (sent as `billing_cycle.interval`) and `billing_cycle_frequency` (sent as `billing_cycle.frequency`) parameters to list prices operation
- Added `dropped` to `PaymentAttemptStatus`, in both API and webhook entities
- Added `chargeback_warning_reverse` to the webhook adjustment `Action`
- Added `adjustments_totals` to `Transaction`, matching the API field name

### Fixed

- `Transaction` now reads `adjustments_totals` when transactions are requested with the `adjustments_totals` include. It previously read `adjustment_totals`, so the totals were always `None`
- `currency_code` is now optional and nullable when creating or updating a discount, matching the API where `currency_code` is only required for `flat` and `flat_per_seat` discount types

### Deprecated

- `Transaction.adjustment_totals` is deprecated, use `Transaction.adjustments_totals` instead. Both return the same value

## 1.16.1 - 2026-10-26

### Fixed

- Webhook signature verification no longer writes the received or calculated signature to the debug log
- `Verifier.verify()` now rejects webhooks whose timestamp is more than `maximum_variance` seconds in the future, as well as in the past

## 1.16.0 - 2026-10-23

### Added

- Added support for verifications
  - `Client.verifications.list`
  - `Client.verifications.get`
- Added support for countries
  - `Client.countries.list`
- Added support for currencies
  - `Client.currencies.list`
- Added `verification.read` to `ApiKeyPermission` (permissions on `api_key.*` events)
- Added support for metrics explore. See [related changelog](https://developer.paddle.com/changelog/2026/explore-metrics-api?utm_source=dx&utm_medium=paddle-python-sdk)
  - `Client.metrics.list_explore_entities`
  - `Client.metrics.run_explore_query`
- Added support for `subscriptions` report type. See [related changelog](https://developer.paddle.com/changelog/2026/subscriptions-report?utm_source=dx&utm_medium=paddle-python-sdk) and [scheduled change filter changelog](https://developer.paddle.com/changelog/2026/subscriptions-report-scheduled-change-filter?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `filter`, `start` (sent as `from`), and `end` (sent as `to`) parameters to list events operation. See [related changelog](https://developer.paddle.com/changelog/2026/event-notification-log-filtering?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `paypal` to transaction payment `method_details`, showing the PayPal account used for a payment attempt. See [related changelog](https://developer.paddle.com/changelog/2026/paypal-transaction-payments?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `view_subscription` to subscription `management_urls` and customer portal session subscription `urls`. See [related changelog](https://developer.paddle.com/changelog/2026/view-subscription-customer-portal-link?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `blocked_by_policy`, `declined_not_retryable`, `preferred_network_not_supported`, and `prepaid_card_not_supported` to `ErrorCode`
- Added `eu_withdrawal` to `SubscriptionHistoryReason`
- Added `ids` filter to list checkout domains operation
- Added `exposed_at` to api_key events

## 1.15.0 - 2026-07-28

### Added

- Added paid trials support: `requires_payment_method`, `unit_price`, and `unit_price_overrides` on price `trial_period`. See [related changelog](https://developer.paddle.com/changelog/2026/paid-trials?utm_source=dx&utm_medium=paddle-python-sdk)
- Added support for checkout domains. See [related changelog](https://developer.paddle.com/changelog/2026/checkout-domains-api?utm_source=dx&utm_medium=paddle-python-sdk)
  - `Client.checkout_domains.list`
  - `Client.checkout_domains.get`
  - `Client.checkout_domains.delete`
  - `Client.checkout_domains.verify_payment_method`
- Added support for `checkouts` report type. See [related changelog](https://developer.paddle.com/changelog/2026/checkouts-report?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `CLP` and `PEN` currency code support. See [related changelog](https://developer.paddle.com/changelog/2026/clp-pen-currencies?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `rotatable` to api_key events. See [related changelog](https://developer.paddle.com/changelog/2026/aws-secrets-manager-rotation?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `balance_movement_date` and `balance_movement_type` filters for payout reconciliation reports. See [related changelog](https://developer.paddle.com/changelog/2026/payout-reconciliation-report-filters?utm_source=dx&utm_medium=paddle-python-sdk)
- Added support for subscription history. See [related changelog](https://developer.paddle.com/changelog/2026/subscription-history?utm_source=dx&utm_medium=paddle-python-sdk)
  - `Client.subscriptions.list_history`
- Added `type` to subscription `discount`
- Added `consent_requirements` to subscriptions
- Added `next_billed_at` filter to list subscriptions operation
- Added `checkout_domain.read`, `checkout_domain.write`, `client_token.read`, `client_token.write`, `metrics.read`, and `subscription_history.read` to `ApiKeyPermission` (permissions on `api_key.*` events)

### Changed

- `trial_period` fields are now typed as `PriceTrialPeriod` (subclass of `Duration`, backwards compatible)

## 1.14.1 - 2026-04-21

### Fixed

- Fixed a handler leak in `Client.null_logger()` where a new `NullHandler` was attached to the shared `"null_logger"` logger on every `Client` instantiation. The `NullHandler` is now only attached when the logger has no handlers configured.

## 1.14.0 - 2026-03-30

### Added

- Added support for metrics endpoints. See [related changelog](https://developer.paddle.com/changelog/2026/metrics-api?utm_source=dx&utm_medium=paddle-python-sdk)
  - `Client.metrics.get_monthly_recurring_revenue`
  - `Client.metrics.get_monthly_recurring_revenue_change`
  - `Client.metrics.get_active_subscribers`
  - `Client.metrics.get_revenue`
  - `Client.metrics.get_refunds`
  - `Client.metrics.get_chargebacks`
  - `Client.metrics.get_checkout_conversion`

## 1.13.1 - 2026-03-25

### Added

- Support for pytest-cov 7.1

## 1.13.0 - 2026-02-04

### Added

- Added support for `wechat_pay` payment method type. See [related changelog](https://developer.paddle.com/changelog/2025/wechat-pay-payment-method?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `api_key_exposure.created` event support. See [related changelog](https://developer.paddle.com/changelog/2025/secret-scanning?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `grand_total_tax` to transaction totals and adjusted totals. See [related changelog](https://developer.paddle.com/changelog/2026/grand-total-tax-field?utm_source=dx&utm_medium=paddle-python-sdk)

### Deprecated
- `CreateBalanceReport` is deprecated, use `CreatePayoutReconciliationReport` instead, see [changelog](https://developer.paddle.com/changelog/2025/payout-reconciliation-report?utm_source=dx&utm_medium=paddle-python-sdk)

## 1.12.0 - 2025-11-12

### Added

- Added additional support for local Korean payment methods. See [related changelog](https://developer.paddle.com/changelog/2025/improved-korean-payment-methods?utm_source=dx&utm_medium=paddle-python-sdk)
- Support for payout reconciliation reports and `remittance_reference`, see [changelog](https://developer.paddle.com/changelog/2025/payout-reconciliation-report?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `location` value for `price.tax_mode`, see [changelog](https://developer.paddle.com/changelog/2025/default-automatic-tax-setting?utm_source=dx&utm_medium=paddle-python-sdk)

### Fixed
- Fixed `ReportsClient.create()` operation type

### Deprecated

- `korea_local` payment method type is deprecated. Use `south_korea_local_card`, `kakao_pay`, `naver_pay`, `payco`, or `samsung_pay` instead.
- `underlying_details` is deprecated on `method_details` and saved `payment_method` responses. Use specific payment method fields such as `south_korea_local_card`.

## 1.11.0 - 2025-10-07

### Added

- Non-catalog discounts on Transactions, see [changelog](https://developer.paddle.com/changelog/2025/custom-discounts?utm_source=dx&utm_medium=paddle-python-sdk)
- Support `retained_fee` field on totals objects to show the fees retained by Paddle for the adjustment.
- Added support for new payment methods `blik`, `mb_way`, `pix` and `upi`. See [related changelog](https://developer.paddle.com/changelog/2025/blik-mbway-payment-methods?utm_source=dx&utm_medium=paddle-python-sdk).
- `ApiError` will now have `retry_after` property set for [too_many_requests](https://developer.paddle.com/errors/shared/too_many_requests?utm_source=dx&utm_medium=paddle-python-sdk) errors

## 1.10.0 - 2025-08-15

### Added

- Added support for filtering events by `event_type` in event list operation, see [related changelog](https://developer.paddle.com/changelog/2025/filter-events-by-type?utm_source=dx&utm_medium=paddle-python-sdk).

## 1.9.0 - 2025-07-31

### Added

- Added support to fetch and update discount groups see [related changelog](https://developer.paddle.com/changelog/2025/discount-groups-new-api-operations?utm_source=dx&utm_medium=paddle-python-sdk)
- Added `exchange_rate` and `fee_rate` to `TransactionPayoutTotals`
- Added `exchange_rate` to `TransactionPayoutTotalsAdjusted`

## 1.8.0 - 2025-07-09

### Added

- Added support for client tokens see [related changelog](https://developer.paddle.com/changelog/2025/client-side-token-api?utm_source=dx&utm_medium=paddle-python-sdk)

## 1.7.0 - 2025-06-27

### Added

- Added support for Korean local payment methods, see [related changelog](https://developer.paddle.com/changelog/2024/korean-payment-methods?utm_source=dx&utm_medium=paddle-python-sdk).
- Added support for `balance` reports, see [related changelog](https://developer.paddle.com/changelog/2025/balance-reports?utm_source=dx&utm_medium=paddle-python-sdk).
- Added support for API key events, see [related changelog](https://developer.paddle.com/changelog/2025/api-key-improvements?utm_source=dx&utm_medium=paddle-python-sdk).
- Added support for discount mode
- Added support for discount group resources, see [related changelog](https://developer.paddle.com/changelog/2025/discount-groups?utm_source=dx&utm_medium=paddle-python-sdk).
- Added `tax_mode` to adjustment create operation
- Support for simulation scenario configuration, see [related changelog](https://developer.paddle.com/changelog/2025/webhook-simulator-scenario-configuration?utm_source=dx&utm_medium=paddle-python-sdk)

## 1.6.1 - 2025-06-10

### Fixed
- Fixed JSON encoding of undefined notification entities
  - `paddle_billing.Notifications.Entities.UndefinedEntity` now implements `to_json` and can be encoded using `paddle_billing.Json.PayloadEncoder`
- Improved type hints throughout SDK

## 1.6.0 - 2025-02-10

### Added

- Added `PreviewTransaction` operation to support transaction previews without location information.

### Fixed

- Transaction preview `currency_code` can now be set to `null`.

## 1.5.0 - 2025-01-28

### Added

- Added `transactions.revise` operation to revise a transaction and added `revised_at` to `Transaction` entity, see [related changelog](https://developer.paddle.com/changelog/2024/revise-transaction-customer-information?utm_source=dx&utm_medium=paddle-python-sdk).
- Added support for `transaction.revised` notification, see [related changelog](https://developer.paddle.com/changelog/2024/revise-transaction-customer-information?utm_source=dx&utm_medium=paddle-python-sdk).
- Added simulation API support [related changelog](https://developer.paddle.com/changelog/2024/webhook-simulator?utm_source=dx&utm_medium=paddle-python-sdk)
  - `Client.simulations.create`
  - `Client.simulations.update`
  - `Client.simulations.get`
  - `Client.simulations.list`
  - `Client.simulation_runs.create`
  - `Client.simulation_runs.get`
  - `Client.simulation_runs.list`
  - `Client.simulation_run_events.replay`
  - `Client.simulation_run_events.get`
  - `Client.simulation_run_events.list`
  - `Client.simulation_types.list`

## 1.4.0 - 2024-12-19

### Added

- Added `on_resume` support to subscription resume and pause operations

## 1.3.1 - 2024-12-17

### Fixed

- Adjustment type in responses is now the correct type

## 1.3.0 - 2024-12-17

### Added

- Support for adjustment type, see [related changelog](https://developer.paddle.com/changelog/2024/refund-credit-full-total?utm_source=dx&utm_medium=paddle-python-sdk)
- Added Vietnamese Dong (`VND`) as a supported currency for payments [related changelog](https://developer.paddle.com/changelog/2024/vietnamese-dong-vnd-supported-currency?utm_source=dx&utm_medium=paddle-python-sdk)

## 1.2.2 - 2024-12-17

### Fixed

- Subscription discount now supports null `starts_at`

## 1.2.1 - 2024-12-04

### Fixed

- Subscription IDs can be omitted when creating customer portal sessions
- Customer portal session customer ID will always be returned as string
- `Client.notifications.replay` now calls correct endpoint

## 1.2.0 - 2024-12-03

### Added

- Support for customer portal sessions, see [related changelog](https://developer.paddle.com/changelog/2024/customer-portal-sessions?utm_source=dx&utm_medium=paddle-python-sdk)
  - `Client.customer_portal_sessions.create`

## 1.1.2 - 2024-11-20

### Fixed
- `paddle_billing.Notifications.Entities.Subscription` and `paddle_billing.Notifications.Entities.SubscriptionCreated` `current_billing_period` would return `None` if `billing_details` was `None`. `current_billing_period` will now return `TimePeriod` when set.

### Added

- Added missing `traffic_source` property to `paddle_billing.Entities.NotificationSetting` entity

## 1.1.1 - 2024-11-14

### Fixed

- `paddle_billing.Entities.PaymentMethod` `type` property is required

## 1.1.0 - 2024-11-14

### Added

- Support for saved payment methods, see [related changelog](https://developer.paddle.com/changelog/2024/saved-payment-methods?utm_source=dx&utm_medium=paddle-python-sdk)
  - `Client.payment_methods.list`
  - `Client.payment_methods.get`
  - `Client.payment_methods.delete`
  - `Client.customers.create_auth_token`

## 1.0.0 - 2024-11-11

### Changed

- `paddle_billing.Resources.Discounts.Operations.CreateDiscount` `expires_at` is now `paddle_billing.Entities.DateTime`
- `paddle_billing.Resources.Discounts.Operations.UpdateDiscount` `expires_at` is now `paddle_billing.Entities.DateTime`
- Transaction and Subscription operation items now allow optional properties to be omitted.
  - The following property types have changed (See UPGRADING.md for further details)
    - `paddle_billing.Resources.Subscriptions.Operations`:
      - `UpdateSubscription.items`
      - `PreviewUpdateSubscription.items`
      - `CreateOneTimeCharge.items`
      - `PreviewOneTimeCharge.items`
    - `paddle_billing.Resources.Transactions.Operations`:
      - `CreateTransaction.items`
      - `UpdateTransaction.items`
      - `PreviewTransactionByAddress.items`
      - `PreviewTransactionByCustomer.items`
      - `PreviewTransactionByIP.items`
- Transaction and Subscription preview responses now support preview products and prices without IDs (see UPGRADING.md for further details)

### Removed
- `get_parameters()` method on request operation classes is now removed or replaced by `to_json()` (see UPGRADING.md for further details)

## 0.3.2 - 2024-11-07

### Fixed

- `paddle_billing.Entities.Shared.TransactionLineItemPreview` `proration` can now be None

## 0.3.1 - 2024-10-14

### Fixed

- Added missing initialization file for `paddle_billing.Resources.IPAddresses`

## 0.3.0 - 2024-10-09

### Added

- Added `product` to `subscription.items[]`, see [related changelog](https://developer.paddle.com/changelog/2024/subscription-items-product?utm_source=dx&utm_medium=paddle-python-sdk)
- Support custom prices when updating and previewing subscriptions, see [related changelog](https://developer.paddle.com/changelog/2024/add-custom-items-subscription)
- Support for `custom_data` on discounts
- Support notification settings pagination, see [related changelog](https://developer.paddle.com/changelog/2024/notification-settings-pagination)
- Support notification settings `active` filter
- `TransactionsClient.get_invoice_pdf` now supports `disposition` parameter, see [related changelog](https://developer.paddle.com/changelog/2024/invoice-pdf-open-in-browser)
- `SubscriptionClient` `preview_update` and `preview_one_time_charge` responses now have `import_meta` property
- Support for `tax_rates_used` on Adjustments
- Added `IPAddressesClient.get_ip_addresses` to support retrieval of Paddle IP addresses
- Support for `proration` on subscription `recurring_transaction_details.line_items[]` and `next_transaction.details.line_items[]`
- Added `AdjustmentsClient.get_credit_note`, see [related changelog](https://developer.paddle.com/changelog/2024/generate-adjustments-credit-notes)

### Changed

- `paddle_billing.Entities.Shared.CustomData` is no longer a `dataclass`
- `NotificationSettingsClient.delete` now returns `None` for `204 No Content` response
- `TimePeriod` is now aligned to API specification:
  - Existing shared `TimePeriod` was renamed to `Duration` (with properties `interval` and `frequency`)
  - New shared `TimePeriod` was added (with properties `starts_at` and `ends_at`)
- Replaced `AdjustmentTimePeriod`, `SubscriptionTimePeriod` and `TransactionTimePeriod` with shared `TimePeriod`
- Replaced `AdjustmentProration`, `SubscriptionProration` and `TransactionProration` with shared `Proration`
- `paddle_billing.Entities.Event` `data` will now be `paddle_billing.Notifications.Entities.SubscriptionCreated` for `subscription.created` events
- `paddle_billing.Entities.Event` `data` will now be `paddle_billing.Notifications.Entities.UndefinedEntity` for unknown event types
- `paddle_billing.Resources.Reports.Operations.CreateReport` is replaced by report specific operations `CreateAdjustmentsReport` | `CreateDiscountsReport` | `CreateProductsAndPricesReport` | `CreateTransactionsReport`
- `paddle_billing.Entities.Notification` `payload` is now `paddle_billing.Entities.Notifications.NotificationEvent`
- `paddle_billing.Entities.Shared.BillingDetails` is no longer used for `billing_details` in request operations
  - `CreateTransaction` now uses `paddle_billing.Resources.Transactions.Operations.Create.CreateBillingDetails`
  - `UpdateTransaction` now uses `paddle_billing.Resources.Transactions.Operations.Update.UpdateBillingDetails`
  - `UpdateSubscription` | `PreviewUpdateSubscription` now uses `paddle_billing.Resources.Subscriptions.Operations.Update.UpdateBillingDetails`

### Fixed

- `PreviewPrice` operation no longer allows empty `items`
- `CustomersClient.credit_balances` can now be filtered by `currency_code`
- Transaction payments `payment_method_id` can be `string` or `None`
- `paddle_billing.Notifications.Verifier` `verify()` now expects `request` to be `paddle_billing.Notifications.Requests.Request` protocol
- Client connection errors will be raised as `requests.exceptions.ConnectionError` instead of an `AttributeError`

### Removed

- `AvailablePaymentMethods` - replaced by `PaymentMethodType`
- Removed `receipt_data` from `CreateOneTimeCharge` and `PreviewOneTimeCharge` subscription operations
- Removed `receipt_data` from `Transaction`
- Removed `paddle_billing.Resources.Transactions.Operations.PreviewTransaction` - replaced by `PreviewTransactionByAddress` | `PreviewTransactionByCustomer` | `PreviewTransactionByIP`

## 0.2.2 - 2024-09-03

### Fixed

- Fixed [bug](https://github.com/PaddleHQ/paddle-python-sdk/pull/24) - set default timeout.

## 0.2.1 - 2024-08-19

### Fixed

- Fix `setup.py` version

## 0.2.0 - 2024-08-05

### Changed

- `PaddleStrEnum` has been re-implement to gracefully handle non-existent values, it is no longer using native enums
- The `paddle_billing.Entities.Subscriptions.SubscriptionItem` price entity is now using the main `paddle_billing.Entities.Price` entity
- Updated the version of `pytest` supported to accept 8.4.0

### Added

- The `paddle_billing.Notifications.Entities.Subscriptions.SubscriptionPrice` entity has been updated to include support for all `Price` properties
- Improved IDE support for Collections, IDEs will now know the variable type when iterating through the collection

### Fixed

- Entity factory methods are consistently static now where previously there were implementations as class methods 

### Removed

- The `paddle_billing.Entities.Subscriptions.SubscriptionPrice` entity which has been removed in favour of reusing `paddle_billing.Entities.Price` entity.


## 0.1.3 - 2024-06-20

### Fixed

- Fixed [bug](https://github.com/PaddleHQ/paddle-python-sdk/issues/10) - raise Paddle API errors


## 0.1.2 - 2024-06-20

### Fixed

- Fixed [bug](https://github.com/PaddleHQ/paddle-python-sdk/pull/12) - corrected import in `NotificationSettingCollection`.

---

## 0.1.1 - 2024-05-24

### Fixed

- Fixed a [bug](https://github.com/PaddleHQ/paddle-python-sdk/issues/7) with `UpdateBusiness` operation.

---

## 0.1.0 - 2024-04-05

### Added:

- Initial release.
