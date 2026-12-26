"""HTTP status check for links found on a page."""

from dataclasses import dataclass
from urllib.parse import urlparse

from playwright.sync_api import APIRequestContext
from playwright.sync_api import Error as PlaywrightError

# External sites answer automated clients with these codes while working fine for people.
BOT_PROTECTION_STATUSES = frozenset({401, 403, 405, 429, 999})


@dataclass(frozen=True)
class LinkResult:
    url: str
    status: int | None
    internal: bool
    error: str = ""

    @property
    def is_broken(self) -> bool:
        if self.status is None:
            return True
        if not self.internal and self.status in BOT_PROTECTION_STATUSES:
            return False
        return self.status >= 400

    @property
    def is_unverified(self) -> bool:
        """The link is alive, but bot protection prevented a real check. Reported, not hidden."""
        return not self.is_broken and self.status is not None and self.status >= 400

    def __str__(self) -> str:
        return f"{self.status or self.error} {self.url}"


def check_link(request: APIRequestContext, url: str, site_url: str, timeout_ms: int = 20_000) -> LinkResult:
    internal = urlparse(url).hostname == urlparse(site_url).hostname
    try:
        response = request.get(url, timeout=timeout_ms, max_retries=1)
    except PlaywrightError as error:
        return LinkResult(url=url, status=None, internal=internal, error=error.message.splitlines()[0])
    try:
        return LinkResult(url=url, status=response.status, internal=internal)
    finally:
        response.dispose()
