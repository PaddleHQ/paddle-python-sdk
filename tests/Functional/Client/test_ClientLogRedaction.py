import logging
from json import dumps
from pathlib import Path
from pytest import fixture

from paddle_billing.Resources.ClientTokens.Operations import CreateClientToken, ListClientTokens
from paddle_billing.Resources.CustomerPortalSessions.Operations import CreateCustomerPortalSession
from paddle_billing.Resources.Events.Operations import ListEvents

from tests.Utils.ReadsFixture import ReadsFixtures

RESOURCES = Path(__file__).parent.parent / "Resources"


def read_fixture(resource: str, fixture: str) -> str:
    return ReadsFixtures.read_raw_json_fixture(fixture, RESOURCES / resource)


API_KEY = "pdl_live_apikey_01jkdpbhazdpn3wpcya45as9tg_6h3qd3uFSi9YCD3OLYAShQI90XTI5vEI"
CLIENT_TOKEN = "live_7d279f61a3499fed520f7cd8c08"
CUSTOMER_AUTH_TOKEN = "pca_01hwyzq8hmdwed5p4jc4hnv6bh_01hwwggymjn0yhhb2gr4p91276_6xaav4lydudt6bgmuefeaf2xnu3umegx"
PORTAL_TOKEN = "pga_eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9._oO12IejzdKmyKTwb7BLjmiILkx4_cSyGjXraOBUI_g"


@fixture
def debug_log(test_logger, test_log_handler):
    previous_level = test_logger.level
    test_logger.setLevel(logging.DEBUG)

    def read() -> str:
        return "\n".join(record.getMessage() for record in test_log_handler.get_logs())

    yield read

    test_logger.setLevel(previous_level)


class TestClientLogRedaction:
    def test_api_key_created_event_key_is_redacted(self, test_client, mock_requests, debug_log):
        body = {
            "data": [
                {
                    "event_id": "evt_01hg0trvbgjfp0avfam8a2yzq1",
                    "event_type": "api_key.created",
                    "occurred_at": "2025-03-26T06:58:38.517522Z",
                    "data": {
                        "id": "apikey_01jkdpbhazdpn3wpcya45as9tg",
                        "name": "CRM integration",
                        "status": "active",
                        "key": API_KEY,
                        "description": None,
                        "permissions": ["customer.read"],
                        "expires_at": None,
                        "last_used_at": None,
                        "created_at": "2025-03-26T06:58:38.517522Z",
                        "updated_at": "2025-03-26T06:58:38.517522Z",
                        "rotatable": True,
                        "exposed_at": None,
                    },
                }
            ],
            "meta": {"request_id": "fa176777-4bca-49ec-aa1e-f53885333cb7", "pagination": {"per_page": 50}},
        }
        mock_requests.get(f"{test_client.base_url}/events", status_code=200, text=dumps(body))

        events = test_client.client.events.list(ListEvents())

        assert '"key": "[REDACTED]"' in debug_log()
        assert API_KEY not in debug_log()
        assert events.items[0].data.key == API_KEY

    def test_non_secret_key_field_is_not_redacted(self, test_client, mock_requests, debug_log):
        body = {"data": [{"key": "account_setup", "token": None, "id": "ver_1"}], "meta": {"request_id": "r"}}
        mock_requests.get(f"{test_client.base_url}/events", status_code=200, text=dumps(body))

        try:
            test_client.client.events.list(ListEvents())
        except Exception:  # The body isn't an event list. Only the log matters here.
            pass

        assert '"key": "account_setup"' in debug_log()

    def test_client_token_create_is_redacted(self, test_client, mock_requests, debug_log):
        mock_requests.post(
            f"{test_client.base_url}/client-tokens",
            status_code=201,
            text=read_fixture("ClientToken", "response/full_entity"),
        )

        response = test_client.client.client_tokens.create(CreateClientToken("Token", "Description"))

        assert '"token": "[REDACTED]"' in debug_log()
        assert CLIENT_TOKEN not in debug_log()
        assert response.token == CLIENT_TOKEN

    def test_client_token_get_is_redacted(self, test_client, mock_requests, debug_log):
        mock_requests.get(
            f"{test_client.base_url}/client-tokens/ctkn_01h8441jn5pcwrfhwh78jqt8hk",
            status_code=200,
            text=read_fixture("ClientToken", "response/full_entity"),
        )

        response = test_client.client.client_tokens.get("ctkn_01h8441jn5pcwrfhwh78jqt8hk")

        assert '"token": "[REDACTED]"' in debug_log()
        assert CLIENT_TOKEN not in debug_log()
        assert response.token == CLIENT_TOKEN

    def test_client_token_list_redacts_every_token(self, test_client, mock_requests, debug_log):
        mock_requests.get(
            f"{test_client.base_url}/client-tokens",
            status_code=200,
            text=read_fixture("ClientToken", "response/list_page_one"),
        )

        response = test_client.client.client_tokens.list(ListClientTokens())

        assert debug_log().count('"token": "[REDACTED]"') == len(response.items) == 3
        for item in response.items:
            assert item.token not in debug_log()

    def test_customer_auth_token_is_redacted(self, test_client, mock_requests, debug_log):
        mock_requests.post(
            f"{test_client.base_url}/customers/ctm_01h8441jn5pcwrfhwh78jqt8hk/auth-token",
            status_code=200,
            text=read_fixture("Customers", "response/auth_token"),
        )

        response = test_client.client.customers.create_auth_token("ctm_01h8441jn5pcwrfhwh78jqt8hk")

        assert '"customer_auth_token": "[REDACTED]"' in debug_log()
        assert CUSTOMER_AUTH_TOKEN not in debug_log()
        assert response.customer_auth_token == CUSTOMER_AUTH_TOKEN

    def test_customer_portal_session_url_tokens_are_redacted(self, test_client, mock_requests, debug_log):
        mock_requests.post(
            f"{test_client.base_url}/customers/ctm_01gysfvfy7vqhpzkq8rjmrq7an/portal-sessions",
            status_code=201,
            text=read_fixture("CustomerPortalSessions", "response/full_entity_multiple"),
        )

        response = test_client.client.customer_portal_sessions.create(
            "ctm_01gysfvfy7vqhpzkq8rjmrq7an",
            CreateCustomerPortalSession(["sub_01h04vsc0qhwtsbsxh3422wjs4", "sub_02h04vsc0qhwtsbsxh3422wjs4"]),
        )

        log_text = debug_log()
        assert "pga_" not in log_text
        assert "overview&token=[REDACTED]" in log_text
        assert "action=cancel_subscription&subscription_id=sub_01h04vsc0qhwtsbsxh3422wjs4&token=[REDACTED]" in log_text
        assert f"token={response.urls.general.overview.split('token=')[1]}" not in log_text
        assert "token=pga_" in response.urls.general.overview

    def test_customer_portal_session_url_tokens_are_redacted_when_ampersands_are_json_escaped(
        self, test_client, mock_requests, debug_log
    ):
        body = read_fixture("CustomerPortalSessions", "response/full_entity_multiple").replace("&", "\\u0026")
        assert "\\u0026token=pga_" in body
        mock_requests.post(
            f"{test_client.base_url}/customers/ctm_01gysfvfy7vqhpzkq8rjmrq7an/portal-sessions",
            status_code=201,
            text=body,
        )

        response = test_client.client.customer_portal_sessions.create(
            "ctm_01gysfvfy7vqhpzkq8rjmrq7an",
            CreateCustomerPortalSession(["sub_01h04vsc0qhwtsbsxh3422wjs4", "sub_02h04vsc0qhwtsbsxh3422wjs4"]),
        )

        log_text = debug_log()
        assert "pga_" not in log_text
        assert "overview\\u0026token=[REDACTED]" in log_text
        assert "&token=pga_" in response.urls.general.overview

    def test_escaped_quote_in_secret_value_does_not_leak_the_rest(self, test_client, mock_requests, debug_log):
        mock_requests.get(
            f"{test_client.base_url}/client-tokens/ctkn_1",
            status_code=200,
            text='{"data": {"token": "abc\\"TAIL_SECRET", "id": "ctkn_1"}}',
        )

        try:
            test_client.client.client_tokens.get("ctkn_1")
        except Exception:  # The partial entity isn't what's under test.
            pass

        assert "TAIL_SECRET" not in debug_log()
        assert '"id": "ctkn_1"' in debug_log()
