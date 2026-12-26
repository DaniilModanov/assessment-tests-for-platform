"""Network helpers: third-party isolation and capture of JSON responses received by the page."""

import re
from typing import Any

from playwright.sync_api import BrowserContext, Page, Response

# Analytics, ads, chat and the consent popup are not under test. They slow pages down, add random
# failures, and test traffic would pollute the company's statistics. Anything outside this list is aborted.
FIRST_PARTY_DOMAINS = ("mb.io", "mb-dev.io", "multibank.com", "multibankgroup.com", "alternative.me")


def third_party_pattern(allowed: tuple[str, ...] = FIRST_PARTY_DOMAINS) -> re.Pattern[str]:
    domains = "|".join(re.escape(domain) for domain in allowed)
    return re.compile(rf"^https?://(?!(?:[\w-]+\.)*(?:{domains})(?:[:/?#]|$))")


def block_third_party(context: BrowserContext) -> None:
    context.route(third_party_pattern(), lambda route: route.abort())


class ResponseRecorder:
    """Keeps the latest JSON body of responses whose URL contains the given part.

    Create it before the navigation, otherwise the first response is missed.
    """

    def __init__(self, page: Page, url_part: str) -> None:
        self._url_part = url_part
        self._responses: list[Response] = []
        page.on("response", self._remember)

    def _remember(self, response: Response) -> None:
        if self._url_part in response.url and response.request.method == "GET" and response.ok:
            self._responses.append(response)

    @property
    def received(self) -> bool:
        return bool(self._responses)

    def latest_json(self) -> Any:
        assert self._responses, f"The page received no successful response for {self._url_part!r}"
        return self._responses[-1].json()
