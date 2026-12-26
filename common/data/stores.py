"""App download link and the store pages it must lead to."""

from dataclasses import dataclass

DOWNLOAD_LINK_HOST = "mbio.go.link"
APP_STORE_ID = "1592119946"
GOOGLE_PLAY_PACKAGE = "com.multibank.app"
APP_NAME = "mb.io"


@dataclass(frozen=True)
class Platform:
    name: str
    user_agent: str
    target: str  # must appear in the redirect target


PLATFORMS = (
    Platform(
        "iPhone",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 "
        "(KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
        f"https://apps.apple.com/app/id{APP_STORE_ID}",
    ),
    Platform(
        "Android",
        "Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36",
        f"play.google.com/store/apps/details?id={GOOGLE_PLAY_PACKAGE}",
    ),
)
