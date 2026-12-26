"""Site header: desktop navigation, account buttons, app popover and the mobile menu."""

import allure
from playwright.sync_api import Locator as PWLocator
from playwright.sync_api import Page

from common.web.component import Component
from core.locator import Locator


class HeaderLocators:
    ROOT = Locator("Header", "header")
    LOGO = Locator("Header logo", "header >> role=link[name='Home']")
    NAV = Locator("Main navigation", "role=navigation[name='Main']")
    NAV_LINKS = Locator("Main navigation links", "role=navigation[name='Main'] >> role=link")
    SIGN_IN = Locator("Sign in button", "header >> role=link[name='Sign in']")
    SIGN_UP = Locator("Sign up button", "header >> role=link[name='Sign up']")
    # The language and app triggers have no accessible name, so their order is the only stable hook.
    APP_TRIGGER = Locator("Download app icon", "header [data-slot='popover-trigger'] >> nth=1")
    POPOVER = Locator("Header popover", "[data-slot='popover-content']")

    MENU_BUTTON = Locator("Open menu button", "role=button[name='Open menu']")
    MENU = Locator("Mobile menu", "[data-slot='sheet-content']")
    MENU_LINKS = Locator("Mobile menu links", "[data-slot='sheet-content'] nav a")
    MENU_CLOSE = Locator("Close menu button", "role=button[name='Close menu']")


class Header(Component):
    @property
    def root(self) -> PWLocator:
        return self.find(HeaderLocators.ROOT)

    @property
    def logo(self) -> PWLocator:
        return self.find(HeaderLocators.LOGO)

    @property
    def nav(self) -> PWLocator:
        return self.find(HeaderLocators.NAV)

    @property
    def nav_links(self) -> PWLocator:
        return self.find(HeaderLocators.NAV_LINKS)

    @property
    def sign_in(self) -> PWLocator:
        return self.find(HeaderLocators.SIGN_IN)

    @property
    def sign_up(self) -> PWLocator:
        return self.find(HeaderLocators.SIGN_UP)

    @property
    def popover(self) -> PWLocator:
        return self.find(HeaderLocators.POPOVER)

    @property
    def menu_button(self) -> PWLocator:
        return self.find(HeaderLocators.MENU_BUTTON)

    @property
    def menu(self) -> PWLocator:
        return self.find(HeaderLocators.MENU)

    @property
    def menu_links(self) -> PWLocator:
        return self.find(HeaderLocators.MENU_LINKS)

    def nav_link(self, name: str) -> PWLocator:
        return self.nav.get_by_role("link", name=name, exact=True)

    @allure.step("Open navigation item '{name}'")
    def go_to(self, name: str) -> None:
        self.nav_link(name).click()

    @allure.step("Open navigation item '{name}' in a new tab")
    def go_to_new_tab(self, name: str) -> Page:
        with self.page.expect_popup() as popup:
            self.nav_link(name).click()
        return popup.value

    @allure.step("Open the app download popover")
    def open_app_popover(self) -> None:
        self.click_to_reveal(HeaderLocators.APP_TRIGGER, HeaderLocators.POPOVER)

    @allure.step("Open the mobile menu")
    def open_menu(self) -> None:
        self.click_to_reveal(HeaderLocators.MENU_BUTTON, HeaderLocators.MENU)

    @allure.step("Close the mobile menu")
    def close_menu(self) -> None:
        self.find(HeaderLocators.MENU_CLOSE).click()
