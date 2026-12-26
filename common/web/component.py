"""Base for anything that lives on a page and is found by named locators."""

from playwright.sync_api import Locator as PWLocator
from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from core.locator import Locator


class Component:
    def __init__(self, page: Page) -> None:
        self.page = page

    def find(self, locator: Locator) -> PWLocator:
        return self.page.locator(locator.selector).describe(locator.name)

    def click_to_reveal(self, trigger: Locator, target: Locator, attempts: int = 10) -> None:
        """Click until the target shows up.

        The server sends ready HTML, and a button is visible before React attaches its handler. A click in
        that gap is lost. The click is repeated only while the target is hidden, so it never toggles back.
        """
        for _ in range(attempts):
            self.find(trigger).click()
            try:
                self.find(target).wait_for(state="visible", timeout=1_000)
                return
            except PlaywrightTimeoutError:
                continue
        raise AssertionError(f"{target.name} did not open after {attempts} clicks on {trigger.name}")
