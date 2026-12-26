"""Scenario 4. Invalid routes, broken links, mobile layout, failed and slow data loading."""

import allure
import pytest
from playwright.sync_api import APIRequestContext, expect

from common.api.market_client import PRICES_PATH, WIDGET_PATH
from common.data.explore import STUB_ASSETS, STUB_CATEGORIES
from common.data.navigation import MOBILE_VIEWPORTS, NAV_NAMES
from common.mocks.market_mock import MarketMock
from common.web.pages.explore_page import ExplorePage
from common.web.pages.home_page import HomePage
from common.web.pages.not_found_page import NotFoundPage
from config.settings import Settings
from core.check import Check
from core.defects import check_defect, known_defect
from core.link_checker import check_link
from core.waits import poll

pytestmark = [pytest.mark.negative, allure.feature("Negative and edge cases")]


@pytest.mark.parametrize(
    "path",
    [
        pytest.param("/this-route-does-not-exist", id="unknown page"),
        pytest.param("/company/unknown", id="unknown nested page"),
        pytest.param("/explore/NOTACOIN", id="unknown asset"),
    ],
)
@allure.title("Invalid route returns 404 and offers a way back: {path}")
def test_invalid_route(not_found_page: NotFoundPage, app_settings: Settings, path: str) -> None:
    response = not_found_page.open_missing(path)

    # A friendly page with status 200 would be indexed by search engines and invisible to monitoring.
    Check.equal(response.status, 404, "HTTP status")
    expect(not_found_page.heading).to_have_text("Page not found")
    expect(not_found_page.header.nav_links).to_have_text(NAV_NAMES)

    not_found_page.home_link.click()
    expect(not_found_page.page).to_have_url(app_settings.page_url())


@known_defect("D-3", "the 404 page has no <title>")
@allure.title("404 page has a document title")
def test_not_found_document_title(not_found_page: NotFoundPage) -> None:
    not_found_page.open_missing("/this-route-does-not-exist")

    expect(not_found_page.heading).to_have_text("Page not found")
    check_defect(not not_found_page.page.title(), "The document title is not empty")


@allure.title("Header and footer have no broken links")
def test_no_broken_links(home_page: HomePage, http: APIRequestContext, app_settings: Settings) -> None:
    home_page.open()
    expect(home_page.header.nav_links).to_have_text(NAV_NAMES)

    anchors = home_page.page.locator("header a[href], footer a[href]")
    urls = sorted(set(anchors.evaluate_all("links => links.map(link => link.href.split('#')[0])")))
    Check.is_true(len(urls) > len(NAV_NAMES), "Links are collected", f"found: {len(urls)}")

    results = [check_link(http, url, site_url=app_settings.base_url) for url in urls]
    allure.attach("\n".join(map(str, results)), "All links", allure.attachment_type.TEXT)
    unverified = [str(result) for result in results if result.is_unverified]
    if unverified:
        allure.attach("\n".join(unverified), "Closed by bot protection", allure.attachment_type.TEXT)

    Check.empty([result for result in results if result.is_broken], "Broken links")


@pytest.mark.parametrize(("width", "height"), MOBILE_VIEWPORTS, ids=lambda value: str(value))
@allure.title("Mobile menu replaces the desktop navigation at {width}x{height}")
def test_mobile_menu(home_page: HomePage, width: int, height: int) -> None:
    home_page.page.set_viewport_size({"width": width, "height": height})
    home_page.open()
    header = home_page.header

    expect(header.nav).to_be_hidden()
    expect(header.menu_button).to_be_visible()

    header.open_menu()
    expect(header.menu).to_be_visible()
    expect(header.menu_links).to_have_text(NAV_NAMES)
    for link in header.menu_links.all():
        expect(link).to_be_in_viewport()

    header.close_menu()
    expect(header.menu).to_be_hidden()


@pytest.mark.parametrize("path", ["", "/explore", "/features", "/company"], ids=lambda path: path or "home")
@allure.title("No horizontal scroll on a 360 px screen: {path}")
def test_no_horizontal_scroll_on_mobile(home_page: HomePage, app_settings: Settings, path: str) -> None:
    home_page.page.set_viewport_size({"width": 360, "height": 800})
    home_page.open_url(app_settings.page_url(path))
    # The footer is the last block, so the layout is complete when it is there.
    expect(home_page.footer.links.last).to_be_visible()

    overflow = home_page.horizontal_overflow_px()
    Check.is_true(overflow <= 0, "The page fits the screen", f"overflow: {overflow}px")


@pytest.mark.mocked
@pytest.mark.parametrize("failure", ["error 500", "no connection"])
@allure.title("The page survives a market data failure and tells the user: {failure}")
def test_market_data_failure(
    explore_page: ExplorePage, market_mock: MarketMock, script_errors: list[str], failure: str
) -> None:
    market_mock.serve(STUB_ASSETS, STUB_CATEGORIES)
    for path in (WIDGET_PATH, PRICES_PATH):
        if failure == "error 500":
            market_mock.fail(path)
        else:
            market_mock.disconnect(path)
    explore_page.open()
    table = explore_page.spot_table

    # The message proves that the page has met the failure. Before it an empty table means only "not loaded yet".
    # The page makes four attempts first, which takes about seven seconds.
    expect(table.retry_message).to_be_visible(timeout=20_000)
    expect(table.rows).to_have_count(0)
    Check.empty(script_errors, "Unhandled script errors")

    # The rest of the site must stay usable.
    explore_page.header.go_to("Company")
    expect(explore_page.heading).to_have_text("Why MultiBank Group?")


@pytest.mark.mocked
@allure.title("The page stays usable when market data never arrives")
def test_market_data_without_answer(
    explore_page: ExplorePage, market_mock: MarketMock, script_errors: list[str]
) -> None:
    market_mock.serve(STUB_ASSETS, STUB_CATEGORIES)
    for path in (WIDGET_PATH, PRICES_PATH):
        market_mock.hang(path)
    with explore_page.page.expect_request(f"**{WIDGET_PATH}*"):
        explore_page.open()
    table = explore_page.spot_table

    # Stubs answer at once, so with a working service the rows would appear within this time.
    shown = poll(explore_page.page, table.rows.count, until=lambda count: count > 0, timeout_ms=5_000)
    Check.equal(shown, 0, "Rows without data")
    expect(table.skeleton.first).to_be_attached()
    Check.empty(script_errors, "Unhandled script errors")

    explore_page.header.go_to("Company")
    expect(explore_page.heading).to_have_text("Why MultiBank Group?")


@pytest.mark.mocked
@allure.title("A slow service shows a placeholder first and prices later")
def test_slow_market_data(explore_page: ExplorePage, market_mock: MarketMock) -> None:
    market_mock.serve(STUB_ASSETS, STUB_CATEGORIES)
    release = market_mock.hold(WIDGET_PATH)

    explore_page.open()
    table = explore_page.spot_table
    expect(table.skeleton.first).to_be_attached()
    expect(table.rows).to_have_count(0)

    release()
    expect(table.rows).to_have_count(len(STUB_CATEGORIES["Hot"]))
    expect(table.skeleton).to_have_count(0)


@pytest.mark.mocked
@allure.title("Prices appear without a reload when the service recovers")
def test_market_data_recovery(explore_page: ExplorePage, market_mock: MarketMock, app_settings: Settings) -> None:
    market_mock.serve(STUB_ASSETS, STUB_CATEGORIES)
    market_mock.fail(WIDGET_PATH)
    # The failure must reach the page before the service recovers, otherwise there is nothing to recover from.
    with explore_page.page.expect_response(lambda response: WIDGET_PATH in response.url and response.status == 500):
        explore_page.open()
    expect(explore_page.spot_table.rows).to_have_count(0)

    # The latest stub wins, so the same address starts to answer normally.
    market_mock.serve(STUB_ASSETS, STUB_CATEGORIES)
    expect(explore_page.spot_table.rows).to_have_count(
        len(STUB_CATEGORIES["Hot"]), timeout=app_settings.market_data_timeout_ms
    )


@pytest.mark.mocked
@known_defect("D-1", "without the price service every asset costs $0.00")
@allure.title("Assets are not shown with a zero price when only the price service fails")
def test_no_zero_prices_without_price_service(
    explore_page: ExplorePage, market_mock: MarketMock, app_settings: Settings
) -> None:
    market_mock.serve(STUB_ASSETS, STUB_CATEGORIES)
    market_mock.fail(PRICES_PATH)
    explore_page.open()
    table = explore_page.spot_table
    # Either outcome ends the wait: an error message is the correct one.
    expect(table.rows.or_(table.retry_message).first).to_be_visible(timeout=app_settings.market_data_timeout_ms)

    zero_prices = [f"{row.symbol} {row.price}" for row in table.read_rows() if row.price == "$0.00"]
    check_defect(bool(zero_prices), "No asset has a false zero price", ", ".join(zero_prices))
