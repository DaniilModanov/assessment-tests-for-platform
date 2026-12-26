"""Client for the same public endpoints the Explore page calls."""

from typing import Any

import allure
from playwright.sync_api import APIRequestContext

from common.api.models import Instrument, Price, WidgetCategory
from config.settings import Settings

WIDGET_PATH = "/api/io/v1/market/widget"
INSTRUMENTS_PATH = "/api/io/v1/market/instruments"
PRICES_PATH = "/api/io/v1/marketdata/prices"
CHART_PATH = "/api/io/v1/marketdata/chart-data"


class MarketClient:
    def __init__(self, request: APIRequestContext, settings: Settings) -> None:
        self._request = request
        self._settings = settings

    def _get(self, url: str, params: dict[str, str | float | bool] | None = None) -> Any:
        with allure.step(f"GET {url}"):
            response = self._request.get(url, params=params, timeout=self._settings.navigation_timeout_ms)
            assert response.status == 200, f"GET {url} returned {response.status}: {response.text()[:300]}"
            return response.json()

    def categories(self) -> list[WidgetCategory]:
        body = self._get(f"{self._settings.core_api_url}{WIDGET_PATH}")
        return [WidgetCategory.model_validate(item) for item in body]

    def instruments(self) -> list[Instrument]:
        body = self._get(f"{self._settings.core_api_url}{INSTRUMENTS_PATH}")
        return [Instrument.model_validate(item) for item in body]

    def prices(self, quote: str = "USDT") -> list[Price]:
        body = self._get(f"{self._settings.market_data_url}{PRICES_PATH}", params={"quote": quote})
        return [Price.model_validate(item) for item in body]
