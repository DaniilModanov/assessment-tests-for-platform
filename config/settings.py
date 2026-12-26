"""Runtime settings. Every value can be overridden with an environment variable."""

import os
from dataclasses import dataclass, field


def _env(name: str, default: str) -> str:
    return os.getenv(name, default).rstrip("/")


def _env_flag(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    base_url: str = field(default_factory=lambda: _env("BASE_URL", "https://mb.io"))
    locale: str = field(default_factory=lambda: _env("SITE_LOCALE", "en"))
    trade_url: str = field(default_factory=lambda: _env("TRADE_URL", "https://trade.mb.io"))
    core_api_url: str = field(default_factory=lambda: _env("CORE_API_URL", "https://core-api.mb.io"))
    market_data_url: str = field(
        default_factory=lambda: _env("MARKET_DATA_URL", "https://mbg-market-data-service.mb.io")
    )
    # The App Store listing is regional: it exists in AE and is absent in US and GB.
    store_country: str = field(default_factory=lambda: _env("STORE_COUNTRY", "ae"))
    block_third_party: bool = field(default_factory=lambda: _env_flag("BLOCK_THIRD_PARTY", True))

    navigation_timeout_ms: int = 30_000
    expect_timeout_ms: int = 10_000
    # Prices arrive after hydration and several API calls, so they get a larger budget.
    market_data_timeout_ms: int = 20_000

    def page_url(self, path: str = "") -> str:
        """Absolute URL of a localized page: page_url("/explore") -> https://mb.io/en/explore."""
        return f"{self.base_url}/{self.locale}{path}"


settings = Settings()
