"""Screenshot comparison with a tolerance for anti-aliasing noise."""

import io
from pathlib import Path

import allure
from PIL import Image, ImageChops


class VisualComparer:
    """Baselines are stored per browser and OS: fonts are rendered differently everywhere.

    The limit is a number of pixels, not a share of the image. A missing menu item changes about 250 pixels.
    That is 0.3% of the header and even less of a full page, so a limit of 1% would hide it.
    """

    def __init__(self, baseline_dir: Path, update: bool, pixel_threshold: int = 25, max_diff_pixels: int = 50) -> None:
        self.baseline_dir = baseline_dir
        self.update = update
        self.pixel_threshold = pixel_threshold
        self.max_diff_pixels = max_diff_pixels

    def baseline_path(self, name: str) -> Path:
        return self.baseline_dir / f"{name}.png"

    def save_baseline(self, name: str, screenshot: bytes) -> None:
        self.baseline_dir.mkdir(parents=True, exist_ok=True)
        self.baseline_path(name).write_bytes(screenshot)

    def assert_matches(self, name: str, screenshot: bytes) -> None:
        expected = Image.open(self.baseline_path(name)).convert("RGB")
        actual = Image.open(io.BytesIO(screenshot)).convert("RGB")
        if expected.size != actual.size:
            self._attach(name, expected, actual)
            raise AssertionError(f"{name}: size changed from {expected.size} to {actual.size}")

        mask = self._difference_mask(expected, actual)
        different = mask.histogram()[255]
        if different > self.max_diff_pixels:
            self._attach(name, expected, actual, mask)
            raise AssertionError(f"{name}: {different} pixels differ, allowed {self.max_diff_pixels}")

    def _difference_mask(self, expected: Image.Image, actual: Image.Image) -> Image.Image:
        """White where any colour channel differs by more than the threshold."""
        red, green, blue = ImageChops.difference(expected, actual).split()
        strongest = ImageChops.lighter(ImageChops.lighter(red, green), blue)
        return strongest.point(lambda value: 255 if value > self.pixel_threshold else 0)

    @staticmethod
    def _attach(name: str, *images: Image.Image) -> None:
        for label, image in zip(("expected", "actual", "diff"), images, strict=False):
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            allure.attach(buffer.getvalue(), f"{name}: {label}", allure.attachment_type.PNG)
