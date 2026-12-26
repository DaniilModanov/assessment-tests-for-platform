"""Checks of the framework itself. A checker that cannot fail proves nothing."""

import io
from pathlib import Path

import allure
import pytest
from PIL import Image, ImageDraw

from core.link_checker import LinkResult
from core.network import third_party_pattern
from core.visual import VisualComparer

pytestmark = [pytest.mark.unit, allure.feature("Framework")]


@pytest.mark.parametrize(
    ("status", "internal", "broken", "unverified"),
    [
        pytest.param(200, True, False, False, id="internal ok"),
        pytest.param(404, True, True, False, id="internal missing"),
        pytest.param(403, True, True, False, id="internal forbidden"),
        pytest.param(403, False, False, True, id="external bot protection"),
        pytest.param(404, False, True, False, id="external missing"),
        pytest.param(None, False, True, False, id="no answer"),
    ],
)
@allure.title("Link status is interpreted correctly")
def test_link_result(status: int | None, internal: bool, broken: bool, unverified: bool) -> None:
    result = LinkResult(url="https://example.com", status=status, internal=internal)

    assert result.is_broken is broken
    assert result.is_unverified is unverified


@pytest.mark.parametrize(
    ("url", "blocked"),
    [
        ("https://mb.io/en", False),
        ("https://core-api.mb.io/api/io/v1/market/widget", False),
        ("https://token.multibank.com/en", False),
        ("https://www.googletagmanager.com/gtm.js?id=mb.io", True),
        ("https://notmb.io/script.js", True),
        ("https://mb.io.example.com/", True),
    ],
)
@allure.title("Only third-party requests are blocked")
def test_third_party_pattern(url: str, blocked: bool) -> None:
    assert bool(third_party_pattern().match(url)) is blocked


def _png(*, stain: int = 0) -> bytes:
    image = Image.new("RGB", (100, 100), "navy")
    if stain:
        ImageDraw.Draw(image).rectangle((0, 0, stain - 1, stain - 1), fill="white")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


@allure.title("Screenshot comparison ignores noise and notices a real change")
def test_visual_comparer(tmp_path: Path) -> None:
    comparer = VisualComparer(tmp_path, update=False)
    comparer.save_baseline("block", _png())

    comparer.assert_matches("block", _png(stain=5))  # 25 pixels
    with pytest.raises(AssertionError, match="pixels differ"):
        comparer.assert_matches("block", _png(stain=10))  # 100 pixels, less than one short word
