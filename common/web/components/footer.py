"""Site footer with legal links."""

from playwright.sync_api import Locator as PWLocator

from common.web.component import Component
from core.locator import Locator


class FooterLocators:
    LINKS = Locator("Footer links", "role=navigation[name='Footer'] >> role=link")


class Footer(Component):
    @property
    def links(self) -> PWLocator:
        return self.find(FooterLocators.LINKS)
