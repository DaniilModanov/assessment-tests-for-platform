"""Scenario 1. Navigation and layout."""

import re
from itertools import pairwise
from urllib.parse import urlparse

import allure
import pytest
from playwright.sync_api import expect

from common.data.navigation import DESKTOP_VIEWPORTS, INTERNAL_NAV, MBG_TOKEN_NAV, NAV_BREAKPOINT, NAV_NAMES, NavItem
from common.web.pages.home_page import HomePage
from config.settings import Settings
from core.check import Check
from core.geometry import box_of

pytestmark = [pytest.mark.navigation, allure.feature("Navigation and layout")]


@pytest.mark.smoke
@allure.title("Top navigation shows all expected items in the right order")
def test_top_navigation_items(home_page: HomePage) -> None:
    home_page.open()
    header = home_page.header

    expect(header.nav_links).to_have_text(NAV_NAMES)
    for link in header.nav_links.all():
        expect(link).to_be_visible()
    # The link exists before its picture is drawn, so the picture itself is checked.
    expect(header.logo.locator("svg")).to_be_visible()
    expect(header.sign_in).to_be_visible()
    expect(header.sign_up).to_be_visible()


@pytest.mark.parametrize("item", INTERNAL_NAV, ids=lambda item: item.name)
@allure.title("Navigation item opens its own page: {item.name}")
def test_navigation_item_opens_page(home_page: HomePage, app_settings: Settings, item: NavItem) -> None:
    home_page.open()
    home_page.header.go_to(item.name)

    expect(home_page.page).to_have_url(app_settings.page_url(item.path))
    # The URL alone is not enough: client-side routing can change it and render the old page.
    expect(home_page.heading).to_contain_text(item.heading)


@allure.title("$MBG opens the token site in a new tab")
def test_external_navigation_item(home_page: HomePage) -> None:
    home_page.open()
    expect(home_page.header.nav_link(MBG_TOKEN_NAV.name)).to_have_attribute("href", MBG_TOKEN_NAV.href)

    new_tab = home_page.header.go_to_new_tab(MBG_TOKEN_NAV.name)
    new_tab.wait_for_url(re.compile(r"^https://token\."), wait_until="commit")

    host = urlparse(new_tab.url).hostname
    Check.is_true(host in MBG_TOKEN_NAV.landing_domains, "The tab shows the token site", f"host: {host}")
    expect(home_page.page).to_have_url(home_page.url)


@allure.title("Sign in and Sign up lead to the trading platform")
def test_account_buttons(home_page: HomePage, app_settings: Settings) -> None:
    home_page.open()

    expect(home_page.header.sign_in).to_have_attribute("href", f"{app_settings.trade_url}/login")
    expect(home_page.header.sign_up).to_have_attribute("href", f"{app_settings.trade_url}/register")


@pytest.mark.parametrize(("width", "height"), DESKTOP_VIEWPORTS, ids=lambda value: str(value))
@allure.title("Desktop navigation fits one line at {width}x{height}")
def test_navigation_at_desktop_viewports(home_page: HomePage, width: int, height: int) -> None:
    home_page.page.set_viewport_size({"width": width, "height": height})
    home_page.open()
    header = home_page.header

    expect(header.nav_links).to_have_text(NAV_NAMES)
    expect(header.menu_button).to_be_hidden()

    boxes = [box_of(item) for item in (header.logo, *header.nav_links.all(), header.sign_in, header.sign_up)]

    centers = [box.center_y for box in boxes]
    Check.is_true(max(centers) - min(centers) <= 5, "Elements share one line", f"centers: {centers}")
    # One pixel of tolerance: browsers round fractions of a pixel differently.
    overlaps = [f"{left} and {right}" for left, right in pairwise(boxes) if left.right > right.left + 1]
    Check.empty(overlaps, "Elements do not overlap")
    Check.is_true(boxes[-1].right <= width, "The header fits the viewport")


@allure.title("The header switches to the mobile menu exactly at the breakpoint")
def test_navigation_breakpoint(home_page: HomePage) -> None:
    home_page.page.set_viewport_size({"width": NAV_BREAKPOINT, "height": 768})
    home_page.open()
    expect(home_page.header.nav).to_be_visible()
    expect(home_page.header.menu_button).to_be_hidden()

    home_page.page.set_viewport_size({"width": NAV_BREAKPOINT - 1, "height": 768})
    expect(home_page.header.nav).to_be_hidden()
    expect(home_page.header.menu_button).to_be_visible()


@allure.title("The header stays available after scrolling")
def test_header_is_sticky(home_page: HomePage) -> None:
    home_page.open()
    expect(home_page.header.nav).to_be_visible()

    home_page.footer.links.last.scroll_into_view_if_needed()
    expect(home_page.header.nav).to_be_in_viewport()
