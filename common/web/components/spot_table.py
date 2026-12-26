"""Spot market table: category tabs and trading pair rows."""

import re
from dataclasses import dataclass

import allure
from playwright.sync_api import Locator as PWLocator

from common.web.component import Component
from core.locator import Locator

PRICE_FORMAT = re.compile(r"^\$\d{1,3}(,\d{3})*\.\d{2,}$")
CHANGE_FORMAT = re.compile(r"^\d+\.\d{2}%$")


class SpotTableLocators:
    HEADING = Locator("Prices heading", 'role=heading[name="Today\'s top crypto prices"]')
    TAB = Locator("Category '{name}'", "[data-slot='carousel'] button:text-is('{name}')")
    TABS = Locator("Category tabs", "[data-slot='carousel'] button")
    ROWS = Locator("Trading pair rows", "table tbody tr:has(td[id$='_displayName-td'] a)")
    SYMBOLS = Locator("Pair symbols", "table tbody td[id$='_displayName-td'] a span:first-child")
    ROW = Locator("Row of {symbol}", "table tbody tr:has(a[href$='/explore/{symbol}'])")
    RETRY = Locator("Load error message", "text='Please try again'")
    SKELETON = Locator("Loading placeholder", "[data-slot='skeleton']")


@dataclass(frozen=True)
class SpotRow:
    symbol: str
    name: str
    price: str
    change: str
    direction: str  # "up", "down" or "" when the row has no indicator
    href: str
    has_chart: bool


# One call reads the whole table. Prices are redrawn every couple of seconds, and reading cell by cell
# could mix two renders in one result.
_READ_ROWS = """rows => rows.map(row => {
    const cell = name => row.querySelector(`td[id$='_${name}-td']`);
    const labels = [...cell('displayName').querySelectorAll('span')].map(e => e.textContent.trim());
    const change = cell('change')?.querySelector('span');
    return {
        symbol: labels[0] ?? '',
        name: labels[1] ?? '',
        price: cell('price')?.textContent.trim() ?? '',
        change: change?.textContent.trim() ?? '',
        direction: change?.classList.contains('text-success') ? 'up'
                 : change?.classList.contains('text-fail') ? 'down' : '',
        href: cell('displayName').querySelector('a').getAttribute('href'),
        has_chart: !!cell('week-chart')?.querySelector('svg'),
    };
})"""


class SpotTable(Component):
    @property
    def heading(self) -> PWLocator:
        return self.find(SpotTableLocators.HEADING)

    @property
    def tabs(self) -> PWLocator:
        return self.find(SpotTableLocators.TABS)

    @property
    def rows(self) -> PWLocator:
        return self.find(SpotTableLocators.ROWS)

    @property
    def symbol_labels(self) -> PWLocator:
        return self.find(SpotTableLocators.SYMBOLS)

    @property
    def retry_message(self) -> PWLocator:
        return self.find(SpotTableLocators.RETRY)

    @property
    def skeleton(self) -> PWLocator:
        return self.find(SpotTableLocators.SKELETON)

    @allure.step("Select category '{name}'")
    def select_category(self, name: str) -> None:
        self.find(SpotTableLocators.TAB(name=name)).click()

    @allure.step("Open the asset page of {symbol}")
    def open_asset(self, symbol: str) -> None:
        self.find(SpotTableLocators.ROW(symbol=symbol)).get_by_role("link").first.click()

    def read_rows(self) -> list[SpotRow]:
        return [SpotRow(**row) for row in self.rows.evaluate_all(_READ_ROWS)]

    def symbols(self) -> list[str]:
        return [row.symbol for row in self.read_rows()]
