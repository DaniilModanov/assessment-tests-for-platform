import platform
from pathlib import Path

import pytest

from core.visual import VisualComparer

# UI fixtures are reused as is.
from tests.ui.conftest import (  # noqa: F401
    _prepare_context,
    browser_context_args,
    company_page,
    home_page,
    not_found_page,
)


@pytest.fixture
def visual(request: pytest.FixtureRequest, browser_name: str) -> VisualComparer:
    directory = Path(__file__).parent / "baselines" / f"{browser_name}-{platform.system().lower()}"
    return VisualComparer(directory, update=request.config.getoption("--update-baselines"))
