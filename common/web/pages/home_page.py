from playwright.sync_api import Locator as PWLocator

from common.web.base_page import BasePage
from core.locator import Locator


class HomeLocators:
    DOWNLOAD_APP = Locator("Download the app button", "role=link[name='Download the app']")


class HomePage(BasePage):
    path = ""

    @property
    def download_app(self) -> PWLocator:
        return self.find(HomeLocators.DOWNLOAD_APP)

    def download_url(self) -> str:
        url = self.download_app.get_attribute("href")
        assert url, "The download button has no link"
        return url
