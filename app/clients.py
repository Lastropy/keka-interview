import logging
import random
import time
from typing import Optional

import httpx

from app.config import Settings
from app.errors import ExternalServiceError

log = logging.getLogger(__name__)

# 429 = slow down, 5xx = provider broken: worth another try. Other 4xx = our request is wrong.
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class ProviderClient:
    """Keeps the third-party API behind one class (adapter), with bounded retries."""

    def __init__(self, settings: Settings, transport: Optional[httpx.BaseTransport] = None) -> None:
        # transport: tests pass httpx.MockTransport to fake the provider
        self._http = httpx.Client(
            base_url=settings.provider_base_url,
            timeout=settings.provider_timeout_s,
            transport=transport,
        )
        self._max_attempts = settings.provider_max_attempts
        self._base_delay = settings.provider_retry_base_s

    def post_json(self, path: str, body: dict, idempotency_key: Optional[str] = None) -> dict:
        """POST with retries. Pass the same idempotency_key on every attempt so the
        provider can drop duplicates (e.g. the notification id)."""
        headers = {"Idempotency-Key": idempotency_key} if idempotency_key else {}
        reason = ""
        for attempt in range(1, self._max_attempts + 1):
            try:
                resp = self._http.post(path, json=body, headers=headers)
            except httpx.ReadTimeout:
                # Request was SENT; the outcome is unknown. Retrying is safe only with a key.
                if not idempotency_key:
                    log.warning("provider read timeout path=%s, no key -> not retrying", path)
                    raise ExternalServiceError("provider timed out; outcome unknown")
                reason = "read timeout"
            except httpx.TransportError as e:
                # Connect/DNS failure: the provider never got it, so a retry is safe.
                reason = f"unreachable ({type(e).__name__})"
            else:
                if resp.status_code < 400:
                    return resp.json()
                if resp.status_code not in RETRYABLE_STATUS:
                    log.warning("provider rejected path=%s status=%s", path, resp.status_code)
                    raise ExternalServiceError(f"provider rejected request ({resp.status_code})")
                reason = f"status {resp.status_code}"

            log.warning("provider attempt %d/%d failed path=%s: %s",
                        attempt, self._max_attempts, path, reason)
            if attempt < self._max_attempts:
                # Exponential backoff with full jitter: 0..0.2s, 0..0.4s, 0..0.8s ...
                time.sleep(random.uniform(0, self._base_delay * 2 ** (attempt - 1)))

        raise ExternalServiceError(f"provider failed after {self._max_attempts} attempts: {reason}")
