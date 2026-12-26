"""Scenario 3. Marketing banners and app store links."""

from collections.abc import Callable
from urllib.parse import unquote, urlparse

import allure
import pytest
from playwright.sync_api import APIRequestContext, expect

from common.data.explore import BANNERS, Banner
from common.data.stores import APP_NAME, APP_STORE_ID, DOWNLOAD_LINK_HOST, GOOGLE_PLAY_PACKAGE, PLATFORMS, Platform
from common.web.pages.explore_page import ExplorePage
from common.web.pages.home_page import HomePage
from config.settings import Settings
from core.check import Check
from core.geometry import box_of

pytestmark = [pytest.mark.content, allure.feature("Content and links")]


@pytest.mark.parametrize("banner", BANNERS, ids=lambda banner: banner.title)
@allure.title("Banner shows its text, picture and link: {banner.title}")
def test_banner_content(explore_page: ExplorePage, app_settings: Settings, banner: Banner) -> None:
    explore_page.open()
    card = explore_page.banner(banner.title)

    expect(card).to_be_visible()
    expect(card).to_contain_text(banner.call_to_action)
    Check.is_true(explore_page.is_image_loaded(card.locator("img")), "The picture is loaded")
    if banner.links_to_login:
        expect(card).to_have_attribute("href", f"{app_settings.trade_url}/login")


@pytest.mark.smoke
@allure.title("Banners stand in one row between the page title and the spot market")
def test_banner_region(explore_page: ExplorePage) -> None:
    explore_page.open()
    cards = [explore_page.banner(banner.title) for banner in BANNERS]
    for card in cards:
        expect(card).to_be_visible()

    title, spot = box_of(explore_page.heading), box_of(explore_page.spot_heading)
    boxes = [box_of(card) for card in cards]

    Check.is_true(all(box.top >= title.bottom for box in boxes), "Banners are under the title")
    Check.is_true(all(box.bottom <= spot.top for box in boxes), "Banners are above the market")
    tops, lefts = [box.top for box in boxes], [box.left for box in boxes]
    Check.is_true(max(tops) - min(tops) <= 2, "Banners share one row", f"tops: {tops}")
    Check.equal(lefts, sorted(lefts), "Banners keep the expected order")


@allure.title("Download button leads to the store redirect link")
def test_download_button(home_page: HomePage) -> None:
    home_page.open()

    expect(home_page.download_app).to_be_visible()
    Check.equal(urlparse(home_page.download_url()).hostname, DOWNLOAD_LINK_HOST, "Download link host")


@allure.title("Header icon opens a QR code for the app")
def test_download_popover(home_page: HomePage) -> None:
    home_page.open()
    home_page.header.open_app_popover()

    expect(home_page.header.popover).to_contain_text("Scan the QR code to download the app")
    expect(home_page.header.popover.locator("svg")).to_be_visible()


@pytest.mark.parametrize("platform", PLATFORMS, ids=lambda platform: platform.name)
@allure.title("Download link sends {platform.name} to its own store")
def test_download_link_redirect(
    home_page: HomePage, http_as: Callable[[str], APIRequestContext], platform: Platform
) -> None:
    home_page.open()
    link = home_page.download_url()

    # Only the first redirect is read: Android gets an intent:// address that no HTTP client can open.
    response = http_as(platform.user_agent).get(link, max_redirects=0)
    target = unquote(response.headers.get("location", ""))

    Check.is_true(response.status in {301, 302, 307}, "The link redirects", f"status: {response.status}")
    Check.is_true(platform.target in target, f"Redirect target is the {platform.name} store", target)


@allure.title("Google Play listing exists")
def test_google_play_listing(http: APIRequestContext) -> None:
    response = http.get("https://play.google.com/store/apps/details", params={"id": GOOGLE_PLAY_PACKAGE, "hl": "en"})
    Check.equal(response.status, 200, "Google Play status")
    Check.is_true(APP_NAME in response.text(), "The listing belongs to mb.io")


@allure.title("App Store listing exists in the configured country")
def test_app_store_listing(http: APIRequestContext, app_settings: Settings) -> None:
    # Apple's public lookup answers for an explicit country. The web page depends on the runner's location.
    response = http.get(
        "https://itunes.apple.com/lookup", params={"id": APP_STORE_ID, "country": app_settings.store_country}
    )
    Check.equal(response.status, 200, "App Store lookup status")
    apps = response.json()["results"]
    Check.equal(len(apps), 1, f"Listings in country '{app_settings.store_country}'")
    Check.is_true(APP_NAME in apps[0]["trackName"], "The listing belongs to mb.io", apps[0]["trackName"])
