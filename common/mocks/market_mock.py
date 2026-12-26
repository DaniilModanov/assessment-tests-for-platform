"""Stubs for the market data services: fixed prices and controlled failures."""

import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import allure
from playwright.sync_api import BrowserContext, Route

from common.api.market_client import CHART_PATH, INSTRUMENTS_PATH, PRICES_PATH, WIDGET_PATH
from config.settings import Settings

JsonBody = list[dict[str, Any]] | dict[str, Any]


@dataclass(frozen=True)
class Asset:
    symbol: str
    name: str
    price: float
    change: float  # fraction: 0.0293 means +2.93%


class MarketMock:
    def __init__(self, context: BrowserContext, settings: Settings) -> None:
        self._context = context
        # The page and the API live on different hosts, so the browser requires CORS headers.
        self._headers = {
            "access-control-allow-origin": settings.base_url,
            "access-control-allow-credentials": "true",
        }

    @allure.step("Stub market data with fixed prices")
    def serve(self, assets: list[Asset], categories: dict[str, list[str]]) -> None:
        self._reply(
            WIDGET_PATH,
            [{"id": n.lower(), "name": n, "highlighted": s, "items": s} for n, s in categories.items()],
        )
        self._reply(INSTRUMENTS_PATH, [self._instrument(asset) for asset in assets])
        self._reply(PRICES_PATH, [self._price(asset) for asset in assets])
        self._reply(CHART_PATH, {"interval": "1h", "base": "", "quote": "USDT", "values": []})

    @allure.step("Make {path} answer with status {status}")
    def fail(self, path: str, status: int = 500) -> None:
        self._route(path, lambda route: route.fulfill(status=status, body="", headers=self._headers))

    @allure.step("Drop the connection to {path}")
    def disconnect(self, path: str) -> None:
        self._route(path, lambda route: route.abort())

    @allure.step("Leave requests to {path} without an answer")
    def hang(self, path: str) -> None:
        self._route(path, lambda _route: None)

    @allure.step("Hold requests to {path} until they are released")
    def hold(self, path: str) -> Callable[[], None]:
        """Simulate a slow service. Returns a function that lets the requests through."""
        waiting: list[Route] = []
        released = False

        def handler(route: Route) -> None:
            if released:
                route.fallback()
            else:
                waiting.append(route)

        def release() -> None:
            nonlocal released
            released = True
            for route in waiting:
                route.fallback()

        self._route(path, handler)
        return release

    @staticmethod
    def _pattern(path: str) -> str:
        return f"**{path}*"

    def _route(self, path: str, handler: Callable[[Route], object]) -> None:
        self._context.route(self._pattern(path), handler)

    def _reply(self, path: str, body: JsonBody) -> None:
        def handler(route: Route) -> None:
            route.fulfill(json=body, headers=self._headers)

        self._route(path, handler)

    @staticmethod
    def _instrument(asset: Asset) -> dict[str, Any]:
        return {
            "code": asset.symbol,
            "symbol": asset.symbol,
            "displayName": asset.name,
            "type": "crypto",
            "precision": 8,
            "tradeEnabled": True,
            "image": f"https://static.mb-dev.io/exchange/coins/{asset.symbol.lower()}.png",
        }

    @staticmethod
    def _price(asset: Asset) -> dict[str, Any]:
        return {
            "timestamp": int(time.time()),
            "base": asset.symbol,
            "quote": "USDT",
            "open": asset.price,
            "close": asset.price,
            "high": asset.price,
            "low": asset.price,
            "changePercent": asset.change,
            "changePercentFormatted": f"{asset.change * 100:.2f}",
        }
