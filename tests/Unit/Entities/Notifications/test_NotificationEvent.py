from datetime import datetime, timezone
from json import dumps, loads
from pytest import mark
from importlib import import_module

from paddle_billing.Json import PayloadEncoder
from paddle_billing.Entities.Notifications import NotificationEvent

from paddle_billing.Notifications.Entities.ApiKey import ApiKey
from paddle_billing.Notifications.Entities.ApiKeyRotation import ApiKeyRotation
from paddle_billing.Notifications.Entities.ApiKeys import ApiKeyRotationStatus
from paddle_billing.Notifications.Entities.Report import Report
from paddle_billing.Notifications.Entities.Reports import ReportFilterName, ReportType
from paddle_billing.Notifications.Entities.Shared import ErrorCode, PaymentMethodType, TransactionPaypal
from paddle_billing.Notifications.Entities.Subscription import Subscription
from paddle_billing.Notifications.Entities.SubscriptionCreated import SubscriptionCreated
from paddle_billing.Notifications.Entities.Transaction import Transaction
from paddle_billing.Notifications.Entities.UndefinedEntity import UndefinedEntity

from tests.Utils.ReadsFixture import ReadsFixtures


class TestNotificationEvent:
    @mark.parametrize(
        "event_type, entity_name",
        [
            ("address.created", "Address"),
            ("address.imported", "Address"),
            ("address.updated", "Address"),
            ("adjustment.created", "Adjustment"),
            ("adjustment.updated", "Adjustment"),
            ("api_key.created", "ApiKey"),
            ("api_key.expired", "ApiKey"),
            ("api_key.expiring", "ApiKey"),
            ("api_key_exposure.created", "ApiKeyExposure"),
            ("api_key.revoked", "ApiKey"),
            ("api_key_rotation.created", "ApiKeyRotation"),
            ("api_key_rotation.updated", "ApiKeyRotation"),
            ("api_key.updated", "ApiKey"),
            ("business.created", "Business"),
            ("business.imported", "Business"),
            ("business.updated", "Business"),
            ("customer.created", "Customer"),
            ("customer.imported", "Customer"),
            ("customer.updated", "Customer"),
            ("discount.created", "Discount"),
            ("discount.imported", "Discount"),
            ("discount.updated", "Discount"),
            ("discount_group.created", "DiscountGroup"),
            ("discount_group.updated", "DiscountGroup"),
            ("payment_method.deleted", "PaymentMethodDeleted"),
            ("payment_method.saved", "PaymentMethod"),
            ("payout.created", "Payout"),
            ("payout.paid", "Payout"),
            ("price.created", "Price"),
            ("price.updated", "Price"),
            ("price.imported", "Price"),
            ("product.created", "Product"),
            ("product.updated", "Product"),
            ("product.imported", "Product"),
            ("subscription.activated", "Subscription"),
            ("subscription.canceled", "Subscription"),
            ("subscription.created", "SubscriptionCreated"),
            ("subscription.imported", "Subscription"),
            ("subscription.past_due", "Subscription"),
            ("subscription.paused", "Subscription"),
            ("subscription.resumed", "Subscription"),
            ("subscription.trialing", "Subscription"),
            ("subscription.updated", "Subscription"),
            ("transaction.billed", "Transaction"),
            ("transaction.canceled", "Transaction"),
            ("transaction.completed", "Transaction"),
            ("transaction.created", "Transaction"),
            ("transaction.paid", "Transaction"),
            ("transaction.past_due", "Transaction"),
            ("transaction.payment_failed", "Transaction"),
            ("transaction.ready", "Transaction"),
            ("transaction.revised", "Transaction"),
            ("transaction.updated", "Transaction"),
            ("report.created", "Report"),
            ("report.updated", "Report"),
        ],
        ids=[
            "address.created",
            "address.imported",
            "address.updated",
            "adjustment.created",
            "adjustment.updated",
            "api_key.created",
            "api_key.expired",
            "api_key.expiring",
            "api_key_exposure.created",
            "api_key.revoked",
            "api_key_rotation.created",
            "api_key_rotation.updated",
            "api_key.updated",
            "business.created",
            "business.imported",
            "business.updated",
            "customer.created",
            "customer.imported",
            "customer.updated",
            "discount.created",
            "discount.imported",
            "discount.updated",
            "discount_group.created",
            "discount_group.updated",
            "payment_method.deleted",
            "payment_method.saved",
            "payout.created",
            "payout.paid",
            "price.created",
            "price.updated",
            "price.imported",
            "product.created",
            "product.updated",
            "product.imported",
            "subscription.activated",
            "subscription.canceled",
            "subscription.created",
            "subscription.imported",
            "subscription.past_due",
            "subscription.paused",
            "subscription.resumed",
            "subscription.trialing",
            "subscription.updated",
            "transaction.billed",
            "transaction.canceled",
            "transaction.completed",
            "transaction.created",
            "transaction.paid",
            "transaction.past_due",
            "transaction.payment_failed",
            "transaction.ready",
            "transaction.revised",
            "transaction.updated",
            "report.created",
            "report.updated",
        ],
    )
    def test_notification_event_from_dict(
        self,
        event_type,
        entity_name,
    ):
        entity_module_path = "paddle_billing.Notifications.Entities"

        imported_module = import_module(f"{entity_module_path}.{entity_name}")
        entity_class = getattr(imported_module, entity_name)

        json_data = loads(ReadsFixtures.read_raw_json_fixture(f"notification/entity/{event_type}"))

        notification_event = NotificationEvent.from_dict(
            {
                "data": json_data,
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": event_type,
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert isinstance(notification_event.data, entity_class)
        assert notification_event.notification_id == "ntf_01h8bkrfe7w1vwf8xmytwn51e7"
        assert notification_event.event_id == "evt_01h8bzakzx3hm2fmen703n5q45"
        assert notification_event.event_type == event_type
        assert notification_event.occurred_at.isoformat() == "2023-08-21T11:57:47.390028+00:00"
        assert isinstance(notification_event.data.to_dict(), dict)
        assert notification_event.data.to_dict()["id"] is not None
        assert dumps(notification_event.data, cls=PayloadEncoder, sort_keys=True) == dumps(json_data, sort_keys=True)

    def test_report_created_notification_event_with_boolean_filter_value(self):
        notification_event = NotificationEvent.from_dict(
            {
                "data": loads(
                    ReadsFixtures.read_raw_json_fixture("notification/entity/report.created.payment_attempts")
                ),
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": "report.created",
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert isinstance(notification_event.data, Report)
        assert notification_event.data.type == ReportType.PaymentAttempts
        assert notification_event.data.filters[2].name == ReportFilterName.IsSuccessful
        assert notification_event.data.filters[2].value is True
        assert notification_event.data.to_dict()["filters"][2]["value"] is True

    def test_subscription_created_notification_event_transaction_id(self):
        notification_event = NotificationEvent.from_dict(
            {
                "data": loads(ReadsFixtures.read_raw_json_fixture("notification/entity/subscription.created")),
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": "subscription.created",
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert isinstance(notification_event.data, SubscriptionCreated)

        assert notification_event.data.transaction_id == "txn_01hv8wptq8987qeep44cyrewp9"
        assert isinstance(notification_event.data.to_dict(), dict)
        assert notification_event.data.to_dict()["transaction_id"] == "txn_01hv8wptq8987qeep44cyrewp9"

    @mark.parametrize(
        "event_type",
        [
            ("subscription.activated"),
            ("subscription.canceled"),
            ("subscription.imported"),
            ("subscription.past_due"),
            ("subscription.paused"),
            ("subscription.resumed"),
            ("subscription.trialing"),
            ("subscription.updated"),
        ],
        ids=[
            "subscription.activated",
            "subscription.canceled",
            "subscription.imported",
            "subscription.past_due",
            "subscription.paused",
            "subscription.resumed",
            "subscription.trialing",
            "subscription.updated",
        ],
    )
    def test_subscription_notification_events_without_transaction_id(
        self,
        event_type,
    ):

        notification_event = NotificationEvent.from_dict(
            {
                "data": loads(ReadsFixtures.read_raw_json_fixture(f"notification/entity/{event_type}")),
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": event_type,
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert isinstance(notification_event.data, Subscription)
        assert not hasattr(notification_event.data, "transaction_id")

    def test_unknown_event_type_is_handled(self):
        json_data = loads(ReadsFixtures.read_raw_json_fixture("notification/entity/address.created"))

        notification_event = NotificationEvent.from_dict(
            {
                "data": json_data,
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": "some_unknown_entity.created",
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert notification_event.notification_id == "ntf_01h8bkrfe7w1vwf8xmytwn51e7"
        assert notification_event.event_id == "evt_01h8bzakzx3hm2fmen703n5q45"
        assert notification_event.event_type == "some_unknown_entity.created"
        assert notification_event.occurred_at.isoformat() == "2023-08-21T11:57:47.390028+00:00"
        assert isinstance(notification_event.data, UndefinedEntity)
        assert notification_event.data.to_dict()["id"] == "add_01hv8gq3318ktkfengj2r75gfx"

        assert dumps(notification_event.data, cls=PayloadEncoder, sort_keys=True) == dumps(
            json_data, sort_keys=True, cls=PayloadEncoder
        )

    def test_subscription_notification_event_with_null_discount(self):
        notification_event = NotificationEvent.from_dict(
            {
                "data": loads(ReadsFixtures.read_raw_json_fixture("notification/entity/subscription.trialing")),
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": "subscription.trialing",
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert isinstance(notification_event.data, Subscription)
        assert notification_event.data.discount is None

    def test_subscription_notification_event_discount_without_starts_and_ends_at(self):
        notification_event = NotificationEvent.from_dict(
            {
                "data": loads(ReadsFixtures.read_raw_json_fixture("notification/entity/subscription.paused")),
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": "subscription.paused",
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert isinstance(notification_event.data, Subscription)
        assert notification_event.data.discount.starts_at is None
        assert notification_event.data.discount.ends_at is None

    def test_subscription_notification_event_with_discount(self):
        notification_event = NotificationEvent.from_dict(
            {
                "data": loads(ReadsFixtures.read_raw_json_fixture("notification/entity/subscription.created")),
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": "subscription.created",
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert isinstance(notification_event.data, SubscriptionCreated)
        assert notification_event.data.discount.starts_at.isoformat() == "2024-04-12T10:18:47.635628+00:00"
        assert notification_event.data.discount.ends_at.isoformat() == "2024-05-12T10:18:47.635628+00:00"

    def test_transaction_notification_event_with_paypal_method_details(self):
        data = loads(ReadsFixtures.read_raw_json_fixture("notification/entity/transaction.payment_failed"))
        payment = data["payments"][0]
        payment["error_code"] = "prepaid_card_not_supported"
        payment["method_details"] = {
            "type": "paypal",
            "card": None,
            "underlying_details": None,
            "south_korea_local_card": None,
            "paypal": {"email": "john.doe@example.com", "reference": "B-5X123456AB123456C"},
        }

        notification_event = NotificationEvent.from_dict(
            {
                "data": data,
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": "transaction.payment_failed",
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert isinstance(notification_event.data, Transaction)
        payment = notification_event.data.payments[0]
        assert payment.error_code == ErrorCode.PrepaidCardNotSupported
        assert payment.method_details.type == PaymentMethodType.Paypal
        assert isinstance(payment.method_details.paypal, TransactionPaypal)
        assert payment.method_details.paypal.email == "john.doe@example.com"
        assert payment.method_details.paypal.reference == "B-5X123456AB123456C"

    @mark.parametrize(
        "event_type, expected_exposed_at",
        [
            ("api_key.created", None),
            ("api_key.revoked", "2025-04-01T06:58:38.517522+00:00"),
        ],
    )
    def test_api_key_notification_event_exposed_at(self, event_type, expected_exposed_at):
        notification_event = NotificationEvent.from_dict(
            {
                "data": loads(ReadsFixtures.read_raw_json_fixture(f"notification/entity/{event_type}")),
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": event_type,
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert isinstance(notification_event.data, ApiKey)
        exposed_at = notification_event.data.exposed_at
        assert (exposed_at.isoformat() if exposed_at else None) == expected_exposed_at

    def test_api_key_rotation_notification_event_parses_nested_values(self):
        notification_event = NotificationEvent.from_dict(
            {
                "data": loads(ReadsFixtures.read_raw_json_fixture("notification/entity/api_key_rotation.updated")),
                "notification_id": "ntf_01h8bkrfe7w1vwf8xmytwn51e7",
                "event_type": "api_key_rotation.updated",
                "event_id": "evt_01h8bzakzx3hm2fmen703n5q45",
                "occurred_at": "2023-08-21T11:57:47.390028Z",
            }
        )

        assert isinstance(notification_event.data, ApiKeyRotation)
        assert notification_event.data.api_key_id == "apikey_01jkdpbhazdpn3wpcya45as9tg"
        assert notification_event.data.status == ApiKeyRotationStatus.Completed
        assert notification_event.data.grace_period_seconds == 3600
        assert notification_event.data.new_key_expires_at == datetime(2026, 11, 2, tzinfo=timezone.utc)
        assert notification_event.data.expires_at == datetime(2025, 8, 19, 14, 10, 2, 114209, tzinfo=timezone.utc)
