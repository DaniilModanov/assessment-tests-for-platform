"""Named locator: the selector lives in one place and reports show a readable element name."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Locator:
    name: str
    selector: str

    def __call__(self, **values: str) -> "Locator":
        """Fill the {placeholders} of a template locator."""
        return Locator(name=self.name.format(**values), selector=self.selector.format(**values))

    def __str__(self) -> str:
        return self.name
