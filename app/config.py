import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    provider_base_url: str = os.getenv("PROVIDER_BASE_URL", "https://httpbin.org")
    provider_timeout_s: float = float(os.getenv("PROVIDER_TIMEOUT_S", "3"))
    provider_max_attempts: int = int(os.getenv("PROVIDER_MAX_ATTEMPTS", "3"))
    provider_retry_base_s: float = float(os.getenv("PROVIDER_RETRY_BASE_S", "0.2"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
