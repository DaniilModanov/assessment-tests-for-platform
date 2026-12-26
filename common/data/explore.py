"""Expected content of the Explore page and fixed data for stubbed runs."""

from dataclasses import dataclass

from common.mocks.market_mock import Asset

CATEGORIES = ("Hot", "Gainers", "Losers")
MIN_VISIBLE_PAIRS = 10


@dataclass(frozen=True)
class Banner:
    title: str
    call_to_action: str
    links_to_login: bool


BANNERS = (
    Banner("Earn interest on your assets", "APY", links_to_login=False),
    Banner("Get crypto with your card", "Instant buy", links_to_login=True),
    Banner("Deposits using card or wire transfer", "Top up today", links_to_login=True),
)

BTC = Asset("BTC", "Bitcoin", 48430.0, 0.0293)
MBG = Asset("MBG", "MultiBank Group", 0.11, 0.0)
LTC = Asset("LTC", "Litecoin", 41.93, -0.0129)
SHIB = Asset("SHIB", "Shiba Inu", 0.00000319, 0.0095)

STUB_ASSETS = [MBG, BTC, LTC, SHIB]
STUB_CATEGORIES = {
    "Hot": ["MBG", "BTC", "LTC"],
    "Gainers": ["BTC", "MBG", "LTC"],
    "Losers": ["LTC", "MBG", "BTC"],
}
