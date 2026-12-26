"""Expected navigation. Adding a menu item means adding one line here."""

from dataclasses import dataclass


@dataclass(frozen=True)
class NavItem:
    name: str
    path: str  # relative to the locale root
    heading: str


@dataclass(frozen=True)
class ExternalNavItem:
    name: str
    href: str
    landing_domains: tuple[str, ...]


INTERNAL_NAV = (
    NavItem("Explore", "/explore", "Markets at your fingertips"),
    NavItem("Features", "/features", "The power of crypto is yours"),
    NavItem("OTC Desk", "/features/otc-desk", "Large trades. Zero slippage. Full discretion."),
    NavItem("Company", "/company", "Why MultiBank Group?"),
    NavItem("Support", "/support", "Got questions?"),
    NavItem("Blog", "/blog", "Blog and news"),
)

MBG_TOKEN_NAV = ExternalNavItem(
    "$MBG", "https://token.multibankgroup.com/en", ("token.multibankgroup.com", "token.multibank.com")
)

# Order matters: this is what the user sees from left to right.
NAV_NAMES = [*(item.name for item in INTERNAL_NAV), MBG_TOKEN_NAV.name]

DESKTOP_VIEWPORTS = ((1280, 720), (1366, 768), (1440, 900), (1920, 1080))
MOBILE_VIEWPORTS = ((360, 800), (390, 844), (430, 932))
# The first width that gets the desktop header. One pixel less still shows the mobile one.
NAV_BREAKPOINT = 1024
