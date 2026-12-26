"""Scenario 2. Trading functionality.

Two kinds of checks:
  live    compares the table with the API responses received by the same page. No fixed prices.
  mocked  feeds the page fixed data and checks exact output.
"""

import re

import allure
import pytest
from playwright.sync_api import expect

from common.api.market_client import WIDGET_PATH
from common.data.explore import (
    BTC,
    CATEGORIES,
    LTC,
    MBG,
    MIN_VISIBLE_PAIRS,
    SHIB,
    STUB_ASSETS,
    STUB_CATEGORIES,
)
from common.mocks.market_mock import Asset, MarketMock
from common.web.components.spot_table import CHANGE_FORMAT, PRICE_FORMAT
from common.web.pages.explore_page import ExplorePage
from config.settings import Settings
from core.check import Check
from core.defects import check_defect, known_defect
from core.network import ResponseRecorder
from core.waits import poll

pytestmark = [pytest.mark.spot, allure.feature("Spot market")]


@pytest.mark.smoke
@allure.title("Spot market section renders with categories and trading pairs")
def test_spot_section_renders(explore_page: ExplorePage, app_settings: Settings) -> None:
    explore_page.open()

    expect(explore_page.spot_heading).to_be_visible()
    expect(explore_page.spot_table.heading).to_be_visible(timeout=app_settings.market_data_timeout_ms)
    expect(explore_page.spot_table.tabs).to_have_text(CATEGORIES)
    expect(explore_page.spot_table.rows.nth(MIN_VISIBLE_PAIRS - 1)).to_be_visible(
        timeout=app_settings.market_data_timeout_ms
    )


@pytest.mark.parametrize("category", CATEGORIES)
@allure.title("Category {category} shows the pairs assigned to it by the API")
def test_category_matches_api(explore_page: ExplorePage, app_settings: Settings, category: str) -> None:
    widget = ResponseRecorder(explore_page.page, WIDGET_PATH)
    explore_page.open()
    table = explore_page.spot_table
    expect(table.rows.first).to_be_visible(timeout=app_settings.market_data_timeout_ms)
    table.select_category(category)

    def shown_and_expected() -> tuple[list[str], list[str]]:
        # The list is virtualized: only the top part of the category is in the DOM.
        shown = table.symbols()
        items = next(item["items"] for item in widget.latest_json() if item["name"] == category)
        return shown, items[: len(shown)]

    # The ranking is refreshed in the background, so the table may be one update behind for a moment.
    shown, expected = poll(
        explore_page.page,
        shown_and_expected,
        until=lambda pair: len(pair[0]) >= MIN_VISIBLE_PAIRS and pair[0] == pair[1],
        timeout_ms=app_settings.market_data_timeout_ms,
    )
    Check.is_true(len(shown) >= MIN_VISIBLE_PAIRS, "The category is not empty", f"rows: {len(shown)}")
    Check.equal(shown, expected, f"Pairs and order in {category}")
    Check.equal(len(set(shown)), len(shown), "Pairs do not repeat")


@allure.title("Every trading pair has all data fields in the right format")
def test_pair_fields(explore_page: ExplorePage, app_settings: Settings) -> None:
    explore_page.open()
    table = explore_page.spot_table

    rows = poll(
        explore_page.page,
        table.read_rows,
        until=lambda items: len(items) >= MIN_VISIBLE_PAIRS and all(row.has_chart for row in items),
        timeout_ms=app_settings.market_data_timeout_ms,
    )
    Check.is_true(len(rows) >= MIN_VISIBLE_PAIRS, "The table is filled", f"rows: {len(rows)}")

    problems = []
    for row in rows:
        checks = {
            "symbol": bool(re.fullmatch(r"[A-Z0-9]{2,10}", row.symbol)),
            "name": bool(row.name),
            "price": bool(PRICE_FORMAT.match(row.price)),
            "24h change": bool(CHANGE_FORMAT.match(row.change)),
            "direction": row.direction in {"up", "down"},
            "link": row.href == f"/explore/{row.symbol}",
            "chart": row.has_chart,
        }
        failed = [field for field, passed in checks.items() if not passed]
        if failed:
            problems.append(f"{row.symbol or '<empty>'}: {', '.join(failed)} in {row}")
    Check.empty(problems, "All fields are present and well-formed")


@allure.title("A trading pair opens its asset page")
def test_pair_opens_asset_page(explore_page: ExplorePage, app_settings: Settings) -> None:
    explore_page.open()
    expect(explore_page.spot_table.rows.first).to_be_visible(timeout=app_settings.market_data_timeout_ms)
    explore_page.spot_table.open_asset(BTC.symbol)

    expect(explore_page.page).to_have_url(app_settings.page_url(f"/explore/{BTC.symbol}"))
    expect(explore_page.page).to_have_title(re.compile(rf"{BTC.name} \({BTC.symbol}\)"))


@pytest.mark.mocked
@pytest.mark.parametrize(
    ("asset", "price", "change"),
    [
        pytest.param(BTC, "$48,430.00", "2.93%", id="growth"),
        pytest.param(LTC, "$41.93", "1.29%", id="fall"),
        pytest.param(MBG, "$0.11", "0.00%", id="no change"),
    ],
)
@allure.title("Price and change are formatted correctly: {asset.symbol}")
def test_price_formatting(
    explore_page: ExplorePage, market_mock: MarketMock, asset: Asset, price: str, change: str
) -> None:
    market_mock.serve(STUB_ASSETS, STUB_CATEGORIES)
    explore_page.open()
    table = explore_page.spot_table
    expect(table.rows).to_have_count(len(STUB_CATEGORIES["Hot"]))

    row = next(row for row in table.read_rows() if row.symbol == asset.symbol)
    Check.equal(row.name, asset.name, "Asset name")
    Check.equal(row.price, price, "Price")
    Check.equal(row.change, change, "24h change")


@pytest.mark.mocked
@allure.title("Growth and fall have different indicators")
def test_change_direction(explore_page: ExplorePage, market_mock: MarketMock) -> None:
    market_mock.serve(STUB_ASSETS, STUB_CATEGORIES)
    explore_page.open()
    table = explore_page.spot_table
    expect(table.rows).to_have_count(len(STUB_CATEGORIES["Hot"]))

    # The number has no sign, so the indicator is the only hint. A zero change is not checked, see O-7 in the README.
    directions = {row.symbol: row.direction for row in table.read_rows()}
    Check.equal(directions[BTC.symbol], "up", "Indicator of growth")
    Check.equal(directions[LTC.symbol], "down", "Indicator of a fall")


@pytest.mark.mocked
@allure.title("Switching categories replaces the list and keeps the API order")
def test_category_switch(explore_page: ExplorePage, market_mock: MarketMock) -> None:
    market_mock.serve(STUB_ASSETS, STUB_CATEGORIES)
    explore_page.open()
    table = explore_page.spot_table

    for category in ("Hot", "Gainers", "Losers", "Hot"):
        expected = STUB_CATEGORIES[category]
        table.select_category(category)
        expect(table.symbol_labels).to_have_text(expected)


@pytest.mark.mocked
@known_defect("D-2", "prices below one cent are shown as $0.00")
@allure.title("A price below one cent is not shown as zero")
def test_sub_cent_price(explore_page: ExplorePage, market_mock: MarketMock) -> None:
    market_mock.serve([SHIB], {category: [SHIB.symbol] for category in CATEGORIES})
    explore_page.open()
    expect(explore_page.spot_table.rows).to_have_count(1)

    row = explore_page.spot_table.read_rows()[0]
    Check.is_true(bool(PRICE_FORMAT.match(row.price)), "The price is shown", f"shown: {row.price!r}")
    check_defect(not re.search(r"[1-9]", row.price), "A non-zero price is visible", f"shown: {row.price}")
