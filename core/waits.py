"""Polling for conditions that playwright.expect cannot express."""

import time
from collections.abc import Callable

from playwright.sync_api import Page


def poll[T](
    page: Page, func: Callable[[], T], until: Callable[[T], bool], timeout_ms: int, interval_ms: int = 250
) -> T:
    """Call func until the result satisfies `until`. Return the last result either way.

    The caller asserts on the returned value, so a timeout produces a message about data, not about time.
    The pause goes through Playwright: network events keep being processed while we wait.
    """
    deadline = time.monotonic() + timeout_ms / 1000
    result = func()
    while not until(result) and time.monotonic() < deadline:
        page.wait_for_timeout(interval_ms)
        result = func()
    return result
