from playwright.sync_api import Locator as PWLocator
from playwright.sync_api import Page

from common.web.base_page import BasePage
from common.web.components.spot_table import SpotTable
from config.settings import Settings
from core.locator import Locator


class ExploreLocators:
    SPOT_HEADING = Locator("Spot market heading", "role=heading[name='Spot market']")
    # The card itself: the closest element that holds both the text and the picture.
    BANNER = Locator(
        "Banner '{title}'",
        "xpath=//p[normalize-space()='{title}']/ancestor::*[self::a or self::div][.//img][1]",
    )


class ExplorePage(BasePage):
    path = "/explore"

    def __init__(self, page: Page, settings: Settings) -> None:
        super().__init__(page, settings)
        self.spot_table = SpotTable(page)

    @property
    def spot_heading(self) -> PWLocator:
        return self.find(ExploreLocators.SPOT_HEADING)

    def banner(self, title: str) -> PWLocator:
        return self.find(ExploreLocators.BANNER(title=title))
