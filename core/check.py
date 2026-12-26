"""Plain value assertions that appear as steps in Allure.

Element state is asserted with playwright.expect, which retries. Check is for values already read.
"""

from collections.abc import Collection
from typing import Any

import allure


class Check:
    @staticmethod
    def equal(actual: Any, expected: Any, info: str) -> None:
        with allure.step(f"Check: {info}"):
            assert actual == expected, f"{info}\n  expected: {expected!r}\n  actual:   {actual!r}"

    @staticmethod
    def is_true(condition: bool, info: str, details: str = "") -> None:
        with allure.step(f"Check: {info}"):
            assert condition, f"{info}\n  {details}" if details else info

    @staticmethod
    def empty(problems: Collection[Any], info: str) -> None:
        """Collect-then-assert: one run shows every problem, not only the first one."""
        with allure.step(f"Check: {info}"):
            listing = "\n  ".join(str(problem) for problem in problems)
            assert not problems, f"{info}: {len(problems)} problem(s)\n  {listing}"
