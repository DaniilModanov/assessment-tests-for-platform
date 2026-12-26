"""Behaviour shared by all pages. Pages describe actions and state, tests hold assertions."""

import allure
from playwright.sync_api import Locator as PWLocator
from playwright.sync_api import Page, Response

from common.web.component import Component
from common.web.components.footer import Footer
from common.web.components.header import Header
from config.settings import Settings
from core.locator import Locator

GATEWAY_ERRORS = {502, 503, 504}
GATEWAY_RETRY_PAUSES_MS = (2_000, 5_000)


class SiteUnavailableError(Exception):
    """The site did not answer. This is an environment problem, not a test result."""


class BasePage(Component):
    path = ""

    H1 = Locator("Page heading", "h1")

    def __init__(self, page: Page, settings: Settings) -> None:
        super().__init__(page)
        self.settings = settings
        self.header = Header(page)
        self.footer = Footer(page)

    @property
    def url(self) -> str:
        return self.settings.page_url(self.path)

    def open(self) -> Response:
        return self.open_url(self.url)

    def open_url(self, url: str) -> Response:
        """Open a page and tell an unavailable site from a defect.

        A gateway error is retried and then reported as such. Without this the test would fail with
        "element not found", which sends the investigation in the wrong direction.
        """
        with allure.step(f"Open {url}"):
            response = self._goto(url)
            for pause_ms in GATEWAY_RETRY_PAUSES_MS:
                if response.status not in GATEWAY_ERRORS:
                    break
                self.page.wait_for_timeout(pause_ms)
                response = self._goto(url)
            if response.status in GATEWAY_ERRORS:
                raise SiteUnavailableError(f"{url} keeps answering {response.status}")
            return response

    def _goto(self, url: str) -> Response:
        # "load" waits for every image. Tests wait for the elements they need instead.
        response = self.page.goto(url, wait_until="domcontentloaded")
        assert response is not None, f"No response for {url}"
        return response

    @property
    def heading(self) -> PWLocator:
        return self.find(self.H1)

    def horizontal_overflow_px(self) -> int:
        return int(self.page.evaluate("document.documentElement.scrollWidth - window.innerWidth"))

    @staticmethod
    def is_image_loaded(image: PWLocator) -> bool:
        """An <img> with a broken source is still "visible", so check the decoded size."""
        image.scroll_into_view_if_needed()
        loaded: bool = image.evaluate(
            """async img => {
                if (!img.complete) {
                    await new Promise(done => { img.onload = img.onerror = done; setTimeout(done, 10000); });
                }
                return img.naturalWidth > 0;
            }"""
        )
        return loaded
