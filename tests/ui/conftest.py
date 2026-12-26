from collections.abc import Callable, Iterator
from typing import Any

import allure
import pytest
from playwright.sync_api import APIRequestContext, BrowserContext, Page, Playwright

from common.mocks.market_mock import MarketMock
from common.web.pages.company_page import CompanyPage
from common.web.pages.explore_page import ExplorePage
from common.web.pages.home_page import HomePage
from common.web.pages.not_found_page import NotFoundPage
from config.settings import Settings
from core.network import block_third_party


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict[str, Any]) -> dict[str, Any]:
    return {**browser_context_args, "viewport": {"width": 1440, "height": 900}, "locale": "en-US"}


@pytest.fixture(autouse=True)
def _prepare_context(context: BrowserContext, browser_name: str, app_settings: Settings) -> None:
    allure.dynamic.tag(browser_name)
    context.set_default_navigation_timeout(app_settings.navigation_timeout_ms)
    if app_settings.block_third_party:
        block_third_party(context)


@pytest.fixture
def home_page(page: Page, app_settings: Settings) -> HomePage:
    return HomePage(page, app_settings)


@pytest.fixture
def explore_page(page: Page, app_settings: Settings) -> ExplorePage:
    return ExplorePage(page, app_settings)


@pytest.fixture
def company_page(page: Page, app_settings: Settings) -> CompanyPage:
    return CompanyPage(page, app_settings)


@pytest.fixture
def not_found_page(page: Page, app_settings: Settings) -> NotFoundPage:
    return NotFoundPage(page, app_settings)


@pytest.fixture
def market_mock(context: BrowserContext, app_settings: Settings) -> MarketMock:
    return MarketMock(context, app_settings)


@pytest.fixture
def script_errors(page: Page) -> list[str]:
    """Unhandled script errors of the page, collected from the start of the test."""
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    return errors


@pytest.fixture
def http(playwright: Playwright) -> Iterator[APIRequestContext]:
    """HTTP client without browser cookies."""
    request = playwright.request.new_context()
    yield request
    request.dispose()


@pytest.fixture
def http_as(playwright: Playwright) -> Iterator[Callable[[str], APIRequestContext]]:
    """HTTP client factory: http_as(user_agent). Everything it creates is closed after the test."""
    created: list[APIRequestContext] = []

    def _create(user_agent: str) -> APIRequestContext:
        request = playwright.request.new_context(user_agent=user_agent)
        created.append(request)
        return request

    yield _create
    for request in created:
        request.dispose()
