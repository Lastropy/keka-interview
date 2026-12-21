"""ProviderClient against a fake provider (httpx.MockTransport): no network needed.
The same trick stubs any outbound sender (email, SMS ...) in a domain test."""
import unittest

import httpx

from app.clients import ProviderClient
from app.config import Settings
from app.errors import ExternalServiceError

FAST = Settings(provider_base_url="http://provider", provider_retry_base_s=0)


def fake_provider(responses):
    """Each call pops the next item: an int status code, or an exception class to raise."""
    calls = []

    def handler(request):
        calls.append(request)
        nxt = responses.pop(0)
        if isinstance(nxt, type) and issubclass(nxt, Exception):
            raise nxt("fake", request=request)
        return httpx.Response(nxt, json={"ok": nxt < 400})

    return httpx.MockTransport(handler), calls


class ProviderClientTest(unittest.TestCase):
    def test_retries_5xx_then_succeeds(self):
        transport, calls = fake_provider([503, 503, 200])
        result = ProviderClient(FAST, transport).post_json("/send", {"x": 1})
        self.assertEqual(result, {"ok": True})
        self.assertEqual(len(calls), 3)

    def test_4xx_is_not_retried(self):
        transport, calls = fake_provider([400])
        with self.assertRaises(ExternalServiceError):
            ProviderClient(FAST, transport).post_json("/send", {})
        self.assertEqual(len(calls), 1)

    def test_gives_up_after_max_attempts(self):
        transport, calls = fake_provider([500, 500, 500])
        with self.assertRaises(ExternalServiceError):
            ProviderClient(FAST, transport).post_json("/send", {})
        self.assertEqual(len(calls), 3)

    def test_read_timeout_without_key_is_not_retried(self):
        transport, calls = fake_provider([httpx.ReadTimeout])
        with self.assertRaises(ExternalServiceError):
            ProviderClient(FAST, transport).post_json("/send", {})
        self.assertEqual(len(calls), 1)

    def test_read_timeout_with_key_retries_with_same_key(self):
        transport, calls = fake_provider([httpx.ReadTimeout, 200])
        ProviderClient(FAST, transport).post_json("/send", {}, idempotency_key="n-1")
        self.assertEqual([c.headers["Idempotency-Key"] for c in calls], ["n-1", "n-1"])

    def test_connect_error_is_retried(self):
        transport, calls = fake_provider([httpx.ConnectError, 200])
        ProviderClient(FAST, transport).post_json("/send", {})
        self.assertEqual(len(calls), 2)


if __name__ == "__main__":
    unittest.main()
