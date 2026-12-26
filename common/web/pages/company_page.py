"""Why MultiBank Group page. The menu item is called "Company"."""

from playwright.sync_api import Locator as PWLocator

from common.web.base_page import BasePage
from core.locator import Locator


class CompanyLocators:
    INTRO = Locator("Intro text", "h1 + h2")
    STAT = Locator("Figure '{label}'", "xpath=//span[normalize-space()='{label}']/parent::div")
    SECTION_HEADING = Locator("Section '{heading}'", "role=heading[name='{heading}'][level=2]")
    SECTION_TEXT = Locator("Text of section '{heading}'", "xpath=//h2[normalize-space()='{heading}']/following::p[1]")
    STRENGTHS_HEADING = Locator("Strengths heading", "role=heading[name='The strength behind MultiBank Group']")
    STRENGTH_CARD = Locator("Card '{title}'", "xpath=//span[normalize-space()='{title}']/ancestor::div[.//img][1]")
    CONTACT = Locator("Get in touch button", "role=link[name='Get in touch']")


class CompanyPage(BasePage):
    path = "/company"

    @property
    def intro(self) -> PWLocator:
        return self.find(CompanyLocators.INTRO)

    @property
    def strengths_heading(self) -> PWLocator:
        return self.find(CompanyLocators.STRENGTHS_HEADING)

    @property
    def contact_button(self) -> PWLocator:
        return self.find(CompanyLocators.CONTACT)

    def stat(self, label: str) -> PWLocator:
        return self.find(CompanyLocators.STAT(label=label))

    def section_heading(self, heading: str) -> PWLocator:
        return self.find(CompanyLocators.SECTION_HEADING(heading=heading))

    def section_text(self, heading: str) -> PWLocator:
        return self.find(CompanyLocators.SECTION_TEXT(heading=heading))

    def strength_card(self, title: str) -> PWLocator:
        return self.find(CompanyLocators.STRENGTH_CARD(title=title))
