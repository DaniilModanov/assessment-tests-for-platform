"""Bonus. Contract and consistency of the public market data services."""

import time

import allure
import pytest

from common.api.market_client import MarketClient
from common.data.explore import CATEGORIES
from core.check import Check

pytestmark = [pytest.mark.api, allure.feature("Market data API")]

MAX_PRICE_AGE_SECONDS = 15 * 60
# These trade all the time, so an old price means that the feed has stopped. Other assets may have no trades
# for a while: SHIB was 18 minutes old once, MBG 36 hours. Their age is reported and not judged.
ALWAYS_TRADED = ("BTC", "ETH")


@pytest.mark.smoke
@allure.title("Categories come in the order used by the UI")
def test_categories(market_client: MarketClient) -> None:
    categories = market_client.categories()

    Check.equal(tuple(category.name for category in categories), CATEGORIES, "Category names")
    repeated = [c.name for c in categories if len(set(c.items)) != len(c.items)]
    Check.empty(repeated, "Categories with repeated pairs")


@allure.title("Every listed pair has an instrument and a price")
def test_listed_pairs_are_known(market_client: MarketClient) -> None:
    instruments = {item.code for item in market_client.instruments() if item.display_name and item.image}
    prices = {price.base for price in market_client.prices()}

    problems = [
        f"{category.name}: {symbol} has no {source} data"
        for category in market_client.categories()
        for symbol in category.items
        for source, known in (("instrument", instruments), ("price", prices))
        if symbol not in known
    ]
    Check.empty(problems, "Pairs without data")


@allure.title("Prices are positive and consistent")
def test_prices_are_sane(market_client: MarketClient) -> None:
    listed = set(market_client.categories()[0].items)
    prices = [price for price in market_client.prices() if price.base in listed]
    problems = []
    for price in prices:
        if min(price.open, price.close, price.high, price.low) <= 0:
            problems.append(f"{price.base}: price is not positive")
        if price.low > price.high:
            problems.append(f"{price.base}: low {price.low} is above high {price.high}")
    Check.empty(problems, "Prices with problems")


@allure.title("Prices are fresh")
def test_prices_are_fresh(market_client: MarketClient) -> None:
    now = time.time()
    ages = {price.base: now - price.timestamp for price in market_client.prices()}
    old = {symbol: f"{symbol}: {age / 60:.0f} min" for symbol, age in ages.items() if age > MAX_PRICE_AGE_SECONDS}
    allure.attach("\n".join(old.values()) or "none", "All old prices", allure.attachment_type.TEXT)

    Check.empty([symbol for symbol in ALWAYS_TRADED if symbol not in ages], "Assets without a price")
    Check.empty([old[symbol] for symbol in ALWAYS_TRADED if symbol in old], "Old prices of the main assets")


@allure.title("Gainers perform better than losers")
def test_ranking_makes_sense(market_client: MarketClient) -> None:
    categories = {category.name: category.items for category in market_client.categories()}
    change = {price.base: price.change_percent for price in market_client.prices()}

    # The ranking is cached and lags behind prices, so neighbours can swap. The averages cannot.
    def average(symbols: list[str]) -> float:
        return sum(change[symbol] for symbol in symbols) / len(symbols)

    gainers, losers = average(categories["Gainers"][:5]), average(categories["Losers"][:5])
    Check.is_true(gainers > losers, "Average change of the top five", f"{gainers:.4f} vs {losers:.4f}")
