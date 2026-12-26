"""Tests for known defects: they expect one exact symptom and nothing else."""

import allure
import pytest


class DefectReproducedError(AssertionError):
    """Raised only when the symptom of a known defect is seen."""


def known_defect(defect_id: str, summary: str) -> pytest.MarkDecorator:
    """Mark a test that reproduces a defect from the README.

    Any other failure stays a failure: a page that did not load is not the known defect. A fixed defect
    fails the run too (strict), so the outdated marker is noticed and removed.
    """
    return pytest.mark.xfail(raises=DefectReproducedError, strict=True, reason=f"Known defect {defect_id}: {summary}")


def check_defect(reproduced: bool, info: str, details: str = "") -> None:
    with allure.step(f"Check: {info}"):
        if reproduced:
            raise DefectReproducedError(f"{info}\n  {details}" if details else info)
