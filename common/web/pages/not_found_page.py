from playwright.sync_api import Locator as PWLocator
from playwright.sync_api import Response

from common.web.base_page import BasePage
from core.locator import Locator


class NotFoundLocators:
    HOME_LINK = Locator("Back to Homepage button", "role=link[name='Back to Homepage']")


class NotFoundPage(BasePage):
    @property
    def home_link(self) -> PWLocator:
        return self.find(NotFoundLocators.HOME_LINK)

    def open_missing(self, path: str) -> Response:
        return self.open_url(self.settings.page_url(path))
