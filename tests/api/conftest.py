from collections.abc import Iterator

import pytest
from playwright.sync_api import Playwright

from common.api.market_client import MarketClient
from config.settings import Settings


@pytest.fixture(scope="session")
def market_client(playwright: Playwright, app_settings: Settings) -> Iterator[MarketClient]:
    request = playwright.request.new_context()
    yield MarketClient(request, app_settings)
    request.dispose()
