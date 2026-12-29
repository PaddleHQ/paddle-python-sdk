from collections import Counter
from dataclasses import asdict, dataclass, is_dataclass

import pytest

from paddle_billing.Entities.Shared.CurrencyCode import CurrencyCode
from paddle_billing.Entities.Subscriptions import SubscriptionStatus
from paddle_billing.Notifications.Entities.Shared.CurrencyCode import CurrencyCode as NotificationCurrencyCode
from paddle_billing.PaddleStrEnum import PaddleStrEnum, PaddleStrEnumMeta


def test_paddle_str_enum_works_as_expected():
    class TestCountryCodesEnum(PaddleStrEnum, metaclass=PaddleStrEnumMeta):
        CA: "TestCountryCodesEnum" = "canada"
        US: "TestCountryCodesEnum" = "usa"

    assert isinstance(TestCountryCodesEnum.CA, TestCountryCodesEnum)
    assert isinstance(TestCountryCodesEnum.US, TestCountryCodesEnum)
    assert isinstance(TestCountryCodesEnum("canada"), TestCountryCodesEnum)
    assert isinstance(TestCountryCodesEnum("usa"), TestCountryCodesEnum)
    assert TestCountryCodesEnum.CA == "canada"
    assert TestCountryCodesEnum.US == "usa"
    assert TestCountryCodesEnum("canada") == "canada"
    assert TestCountryCodesEnum("usa") == "usa"
    assert TestCountryCodesEnum.CA.name == "CA"
    assert TestCountryCodesEnum("canada").name == "CA"


def test_dataclass_asdict_returns_expected_paddle_str_enum_value():
    class TestCountryCodesEnum(PaddleStrEnum, metaclass=PaddleStrEnumMeta):
        CA: "TestCountryCodesEnum" = "canada"
        US: "TestCountryCodesEnum" = "usa"

    @dataclass
    class TestDataclass:
        country_code: TestCountryCodesEnum = None

        def get_parameters(self) -> dict[str, str]:
            return asdict(self)

    test_dataclass = TestDataclass(TestCountryCodesEnum.CA)
    assert is_dataclass(test_dataclass)
    assert isinstance(test_dataclass.get_parameters(), dict)
    assert test_dataclass.get_parameters().get("country_code", None) is not None
    assert type(test_dataclass.get_parameters().get("country_code", None)) == TestCountryCodesEnum
    assert test_dataclass.get_parameters().get("country_code", None) == "canada"

    # Test for non-existent enum name
    test_dataclass = TestDataclass(TestCountryCodesEnum.FAKE)
    assert is_dataclass(test_dataclass)
    assert isinstance(test_dataclass.get_parameters(), dict)
    assert test_dataclass.get_parameters().get("country_code", None) is not None
    assert isinstance(test_dataclass.get_parameters().get("country_code", None), TestCountryCodesEnum)
    assert test_dataclass.get_parameters().get("country_code", TestCountryCodesEnum.CA).is_known() is False


def test_paddle_str_enum_gracefully_handles_missing_values():
    class TestCountryCodesEnum(PaddleStrEnum, metaclass=PaddleStrEnumMeta):
        CA: "TestCountryCodesEnum" = "canada"
        US: "TestCountryCodesEnum" = "usa"

    assert isinstance(TestCountryCodesEnum.FR, TestCountryCodesEnum)
    assert isinstance(TestCountryCodesEnum("france"), TestCountryCodesEnum)

    # Via constructor
    assert TestCountryCodesEnum("france") == "france"
    assert TestCountryCodesEnum("france").value == "france"
    assert TestCountryCodesEnum("france").name == "Undefined"
    assert not TestCountryCodesEnum("france").is_known()

    # Via missing attr
    assert TestCountryCodesEnum.France == "france"
    assert TestCountryCodesEnum.France.value == "france"
    assert TestCountryCodesEnum.France.name == "Undefined"
    assert not TestCountryCodesEnum.France.is_known()


@pytest.mark.parametrize("currency_code", ["CLP", "PEN"])
def test_currency_code_knows_clp_and_pen(currency_code):
    assert CurrencyCode(currency_code).is_known()
    assert CurrencyCode(currency_code).name == currency_code
    assert NotificationCurrencyCode(currency_code).is_known()
    assert NotificationCurrencyCode(currency_code).name == currency_code


def test_paddle_str_enum_is_hashable_and_matches_str_hash():
    status = SubscriptionStatus("active")
    unknown = SubscriptionStatus("custom_status")

    assert hash(status) == hash(SubscriptionStatus.Active) == hash("active")
    assert hash(unknown) == hash("custom_status")

    assert status in {SubscriptionStatus.Active, SubscriptionStatus.Trialing}
    assert status in {"active", "trialing"}
    assert unknown in {"custom_status"}
    assert SubscriptionStatus.Canceled not in {SubscriptionStatus.Active, SubscriptionStatus.Trialing}

    assert {"active": "full access"}.get(status) == "full access"
    assert {SubscriptionStatus.Active: "full access"}.get("active") == "full access"
    assert {SubscriptionStatus.Active: "full access"}.get(status) == "full access"

    counts = Counter([SubscriptionStatus.Active, status, "active", SubscriptionStatus.Trialing])
    assert counts[SubscriptionStatus.Active] == 3
    assert counts[SubscriptionStatus.Trialing] == 1


def test_paddle_str_enum_distinct_classes_with_same_value_do_not_collide_as_equal():
    class FirstEnum(PaddleStrEnum, metaclass=PaddleStrEnumMeta):
        Active: "FirstEnum" = "active"

    class SecondEnum(PaddleStrEnum, metaclass=PaddleStrEnumMeta):
        Other: "SecondEnum" = "active"

    mapping = {FirstEnum.Active: "first", SecondEnum.Other: "second"}
    assert len(mapping) == 2
    assert mapping[FirstEnum.Active] == "first"
    assert mapping[SecondEnum.Other] == "second"
