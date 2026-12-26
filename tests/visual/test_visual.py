"""Bonus. Visual regression of blocks without live data."""

import allure
import pytest
from playwright.sync_api import Locator, Page, expect

from common.data.navigation import NAV_NAMES
from common.web.base_page import BasePage
from common.web.pages.company_page import CompanyPage
from common.web.pages.home_page import HomePage
from common.web.pages.not_found_page import NotFoundPage
from core.visual import VisualComparer
from core.waits import poll

pytestmark = [pytest.mark.visual, allure.feature("Visual regression")]


def stable_screenshot(page: Page, target: Locator) -> bytes:
    """Wait until two shots in a row are equal: icons are drawn by scripts after the HTML is shown."""
    shots = [target.screenshot(animations="disabled")]

    def next_shot_is_equal() -> bool:
        shots.append(target.screenshot(animations="disabled"))
        return shots[-1] == shots[-2]

    settled = poll(page, next_shot_is_equal, until=bool, timeout_ms=10_000, interval_ms=300)
    assert settled, "The block keeps changing, a screenshot cannot be compared"
    return shots[-1]


def compare(page: BasePage, visual: VisualComparer, name: str, target: Locator) -> None:
    page.page.wait_for_load_state("load")
    page.page.evaluate("document.fonts.ready")
    screenshot = stable_screenshot(page.page, target)
    if visual.update:
        visual.save_baseline(name, screenshot)
        return
    if not visual.baseline_path(name).exists():
        pytest.skip(f"No baseline {visual.baseline_path(name).parent.name}/{name}. Create: make baselines")
    visual.assert_matches(name, screenshot)


@allure.title("Header looks the same")
def test_header(not_found_page: NotFoundPage, visual: VisualComparer) -> None:
    not_found_page.open_missing("/visual-check")
    expect(not_found_page.header.nav_links).to_have_text(NAV_NAMES)
    expect(not_found_page.header.logo.locator("svg")).to_be_visible()
    compare(not_found_page, visual, "header", not_found_page.header.root)


@allure.title("404 page looks the same")
def test_not_found_page(not_found_page: NotFoundPage, visual: VisualComparer) -> None:
    not_found_page.open_missing("/visual-check")
    expect(not_found_page.home_link).to_be_visible()
    compare(not_found_page, visual, "not-found", not_found_page.page.locator("main"))


@allure.title("Strength card looks the same")
def test_strength_card(company_page: CompanyPage, visual: VisualComparer) -> None:
    company_page.open()
    card = company_page.strength_card("Secure & trusted")
    company_page.is_image_loaded(card.locator("img"))
    compare(company_page, visual, "strength-card", card)


@allure.title("Mobile menu looks the same")
def test_mobile_menu(home_page: HomePage, visual: VisualComparer) -> None:
    home_page.page.set_viewport_size({"width": 390, "height": 844})
    home_page.open()
    home_page.header.open_menu()
    expect(home_page.header.menu_links).to_have_text(NAV_NAMES)
    compare(home_page, visual, "mobile-menu", home_page.header.menu.locator("nav"))
