"""Element position on the page."""

from dataclasses import dataclass

from playwright.sync_api import Locator


@dataclass(frozen=True)
class Box:
    left: float
    top: float
    right: float
    bottom: float

    @property
    def center_y(self) -> float:
        return (self.top + self.bottom) / 2


def box_of(element: Locator) -> Box:
    rect = element.bounding_box()
    assert rect is not None, f"{element} is not rendered, it has no position"
    return Box(rect["x"], rect["y"], rect["x"] + rect["width"], rect["y"] + rect["height"])
