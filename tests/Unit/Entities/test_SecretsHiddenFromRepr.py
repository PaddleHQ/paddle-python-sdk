from json import dumps, loads
from pathlib import Path
from pytest import mark

from paddle_billing.Entities.ApiKey import ApiKey
from paddle_billing.Entities.ApiKeyRotation import ApiKeyRotation
from paddle_billing.Entities.ClientToken import ClientToken
from paddle_billing.Entities.CustomerAuthToken import CustomerAuthToken
from paddle_billing.Entities.CustomerPortalSession import CustomerPortalSession
from paddle_billing.Entities.CustomerPortalSessions import (
    CustomerPortalSessionGeneralUrl,
    CustomerPortalSessionSubscriptionUrl,
)
from paddle_billing.Entities.NotificationSetting import NotificationSetting
from paddle_billing.Entities.Subscriptions.SubscriptionManagementUrls import SubscriptionManagementUrls
from paddle_billing.Json import PayloadEncoder
from paddle_billing.Notifications.Entities.ApiKey import ApiKey as NotificationApiKey
from paddle_billing.Notifications.Entities.ClientToken import ClientToken as NotificationClientToken
from paddle_billing.Notifications.Entities.Simulations.ApiKey import ApiKey as SimulationApiKey
from paddle_billing.Notifications.Entities.Simulations.ClientToken import ClientToken as SimulationClientToken

RESOURCES = Path(__file__).parent.parent.parent / "Functional" / "Resources"
SECRET = "SECRETVALUE_0123456789"


def fixture_data(resource: str, name: str) -> dict:
    return loads((RESOURCES / resource / "_fixtures" / "response" / f"{name}.json").read_text())["data"]


def api_key_data() -> dict:
    return {**fixture_data("ApiKeys", "full_entity"), "key": f"pdl_live_apikey_{SECRET}"}


def rotation_data() -> dict:
    return {**fixture_data("ApiKeys", "rotation_created_entity"), "new_key": f"pdl_live_apikey_{SECRET}"}


# (entity factory, attribute holding the secret, the secret it should still return)
CASES = {
    "NotificationSetting.endpoint_secret_key": (
        lambda: NotificationSetting.from_dict(
            {**fixture_data("NotificationSettings", "full_entity"), "endpoint_secret_key": SECRET}
        ),
        "endpoint_secret_key",
        SECRET,
    ),
    "ClientToken.token": (
        lambda: ClientToken.from_dict({**fixture_data("ClientToken", "full_entity"), "token": SECRET}),
        "token",
        SECRET,
    ),
    "Notification ClientToken.token": (
        lambda: NotificationClientToken.from_dict({**fixture_data("ClientToken", "full_entity"), "token": SECRET}),
        "token",
        SECRET,
    ),
    "Simulation ClientToken.token": (
        lambda: SimulationClientToken.from_dict({"id": "ctkn_1", "token": SECRET}),
        "token",
        SECRET,
    ),
    "CustomerAuthToken.customer_auth_token": (
        lambda: CustomerAuthToken.from_dict({**fixture_data("Customers", "auth_token"), "customer_auth_token": SECRET}),
        "customer_auth_token",
        SECRET,
    ),
    "ApiKey.key": (lambda: ApiKey.from_dict(api_key_data()), "key", f"pdl_live_apikey_{SECRET}"),
    "Notification ApiKey.key": (
        lambda: NotificationApiKey.from_dict(api_key_data()),
        "key",
        f"pdl_live_apikey_{SECRET}",
    ),
    "Simulation ApiKey.key": (
        lambda: SimulationApiKey.from_dict({"id": "apikey_1", "key": f"pdl_live_apikey_{SECRET}"}),
        "key",
        f"pdl_live_apikey_{SECRET}",
    ),
    "ApiKeyRotation.new_key": (
        lambda: ApiKeyRotation.from_dict(rotation_data()),
        "new_key",
        f"pdl_live_apikey_{SECRET}",
    ),
    "CustomerPortalSessionGeneralUrl.overview": (
        lambda: CustomerPortalSessionGeneralUrl.from_dict({"overview": f"https://portal.example/cpl_1?token={SECRET}"}),
        "overview",
        f"https://portal.example/cpl_1?token={SECRET}",
    ),
    "CustomerPortalSessionSubscriptionUrl.cancel_subscription": (
        lambda: CustomerPortalSessionSubscriptionUrl.from_dict(
            {
                "id": "sub_1",
                "cancel_subscription": f"https://portal.example/cpl_1?token={SECRET}",
                "update_subscription_payment_method": "https://portal.example/cpl_1?x=1",
            }
        ),
        "cancel_subscription",
        f"https://portal.example/cpl_1?token={SECRET}",
    ),
    "CustomerPortalSessionSubscriptionUrl.update_subscription_payment_method": (
        lambda: CustomerPortalSessionSubscriptionUrl.from_dict(
            {
                "id": "sub_1",
                "cancel_subscription": "https://portal.example/cpl_1?x=1",
                "update_subscription_payment_method": f"https://portal.example/cpl_1?token={SECRET}",
            }
        ),
        "update_subscription_payment_method",
        f"https://portal.example/cpl_1?token={SECRET}",
    ),
    "CustomerPortalSessionSubscriptionUrl.view_subscription": (
        lambda: CustomerPortalSessionSubscriptionUrl.from_dict(
            {
                "id": "sub_1",
                "cancel_subscription": "https://portal.example/cpl_1?x=1",
                "update_subscription_payment_method": "https://portal.example/cpl_1?x=1",
                "view_subscription": f"https://portal.example/cpl_1?token={SECRET}",
            }
        ),
        "view_subscription",
        f"https://portal.example/cpl_1?token={SECRET}",
    ),
    "SubscriptionManagementUrls.update_payment_method": (
        lambda: SubscriptionManagementUrls.from_dict(
            {"update_payment_method": f"https://portal.example/s?token={SECRET}", "cancel": "https://portal.example/c"}
        ),
        "update_payment_method",
        f"https://portal.example/s?token={SECRET}",
    ),
    "SubscriptionManagementUrls.cancel": (
        lambda: SubscriptionManagementUrls.from_dict(
            {"update_payment_method": None, "cancel": f"https://portal.example/c?token={SECRET}"}
        ),
        "cancel",
        f"https://portal.example/c?token={SECRET}",
    ),
    "SubscriptionManagementUrls.view_subscription": (
        lambda: SubscriptionManagementUrls.from_dict(
            {
                "update_payment_method": None,
                "cancel": "https://portal.example/c",
                "view_subscription": f"https://portal.example/v?token={SECRET}",
            }
        ),
        "view_subscription",
        f"https://portal.example/v?token={SECRET}",
    ),
}


class TestSecretsHiddenFromRepr:
    @mark.parametrize("make_entity, attribute, expected", CASES.values(), ids=CASES.keys())
    def test_repr_and_str_omit_the_secret_but_the_attribute_returns_it(self, make_entity, attribute, expected):
        entity = make_entity()

        assert SECRET not in repr(entity)
        assert SECRET not in str(entity)
        assert getattr(entity, attribute) == expected

    @mark.parametrize("make_entity, attribute, expected", CASES.values(), ids=CASES.keys())
    def test_json_payload_still_carries_the_secret(self, make_entity, attribute, expected):
        payload = loads(dumps(make_entity(), cls=PayloadEncoder))

        assert payload[attribute] == expected

    def test_the_secret_stays_out_of_the_repr_of_an_entity_that_holds_the_urls(self):
        data = fixture_data("CustomerPortalSessions", "full_entity_multiple")
        data["urls"]["general"]["overview"] += f"&token={SECRET}"

        session = CustomerPortalSession.from_dict(data)

        assert SECRET not in repr(session)
        assert f"token={SECRET}" in session.urls.general.overview
