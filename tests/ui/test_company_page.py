"""Scenario 3. About Us > Why MultiBank. On mb.io this page is the Company menu item."""

import re

import allure
import pytest
from playwright.sync_api import expect

from common.data.company import HEADING, INTRO_PHRASE, SECTIONS, STATS, STRENGTHS
from common.web.pages.company_page import CompanyPage
from config.settings import Settings
from core.check import Check
from core.geometry import box_of

pytestmark = [pytest.mark.content, allure.feature("Why MultiBank page")]


@pytest.mark.smoke
@allure.title("The page has a title, an intro and all sections in order")
def test_page_structure(company_page: CompanyPage) -> None:
    company_page.open()

    expect(company_page.heading).to_have_text(HEADING)
    expect(company_page.intro).to_contain_text(INTRO_PHRASE)

    headings = [company_page.section_heading(name) for name in SECTIONS] + [company_page.strengths_heading]
    for heading in headings:
        expect(heading).to_be_visible()
    positions = [box_of(heading).top for heading in headings]
    Check.equal(positions, sorted(positions), "Sections follow each other in the expected order")


@pytest.mark.parametrize(("label", "value_format"), STATS.items(), ids=STATS.keys())
@allure.title("Company figure is filled in: {label}")
def test_company_figures(company_page: CompanyPage, label: str, value_format: str) -> None:
    company_page.open()

    expect(company_page.stat(label)).to_have_text(re.compile(rf"^\s*{value_format}\s*{label}\s*$"))


@pytest.mark.parametrize(("heading", "phrase"), SECTIONS.items(), ids=SECTIONS.keys())
@allure.title("Section has its own text: {heading}")
def test_section_text(company_page: CompanyPage, heading: str, phrase: str) -> None:
    company_page.open()

    expect(company_page.section_heading(heading)).to_be_visible()
    expect(company_page.section_text(heading)).to_contain_text(phrase)


@pytest.mark.parametrize(("title", "phrase"), STRENGTHS.items(), ids=STRENGTHS.keys())
@allure.title("Strength card has text and a picture: {title}")
def test_strength_cards(company_page: CompanyPage, title: str, phrase: str) -> None:
    company_page.open()
    card = company_page.strength_card(title)

    expect(card).to_be_visible()
    expect(card).to_contain_text(phrase)
    Check.is_true(company_page.is_image_loaded(card.locator("img")), "The picture is loaded")


@allure.title("Get in touch opens the contact page")
def test_contact_button(company_page: CompanyPage, app_settings: Settings) -> None:
    company_page.open()
    company_page.contact_button.click()

    expect(company_page.page).to_have_url(app_settings.page_url("/support/contact-us"))
