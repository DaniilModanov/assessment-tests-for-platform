from collections.abc import Generator

import allure
import pytest
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import expect

from config.settings import Settings, settings


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--update-baselines", action="store_true", help="Rewrite visual baselines with current screenshots"
    )


def pytest_configure() -> None:
    expect.set_options(timeout=settings.expect_timeout_ms)


@pytest.fixture(scope="session")
def app_settings() -> Settings:
    return settings


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item: pytest.Item) -> Generator[None, pytest.TestReport, pytest.TestReport]:
    """Attach a screenshot and the URL to Allure when a UI test fails."""
    report = yield
    page = getattr(item, "funcargs", {}).get("page")
    if report.when == "call" and report.failed and page and not page.is_closed():
        try:
            allure.attach(page.screenshot(), "Screenshot", allure.attachment_type.PNG)
            allure.attach(page.url, "URL", allure.attachment_type.URI_LIST)
        except PlaywrightError as error:  # a broken page must not hide the original failure
            allure.attach(str(error), "Screenshot was not taken", allure.attachment_type.TEXT)
    return report
