"""Platform adapters: everything that differs between Instagram, TikTok, and future sources.

The rest of the pipeline only talks to `Platform`. Adding a source means adding a module
here and registering it in PLATFORMS.
"""

from typing import Protocol
from urllib.parse import urlsplit

from ..fetch import Media


class Platform(Protocol):
    name: str  # stored on each post, e.g. "instagram"
    label: str  # shown to people, e.g. "Instagram"

    def matches(self, host: str) -> bool:
        """Whether this platform owns a URL with this hostname."""

    def post_id(self, url: str) -> str | None:
        """The vault ID a URL refers to, without any network call; None if it can't be known
        yet (e.g. short share links), in which case duplicates are caught after download."""

    def identify(self, media: Media) -> tuple[str, str]:
        """(vault ID, canonical link) for downloaded media. Links never keep share tokens."""

    def kind_label(self, kind: str) -> str:
        """What a post kind (video | image | carousel) is called here, e.g. "Reel" or "Video"."""


class UnsupportedURL(ValueError):
    pass


from . import instagram, tiktok  # noqa: E402  (adapters import Platform helpers above)

PLATFORMS: list[Platform] = [instagram.INSTAGRAM, tiktok.TIKTOK]


def host_of(url: str) -> str:
    host = (urlsplit(url).hostname or "").lower()
    return host.removeprefix("www.").removeprefix("m.")


def for_url(url: str) -> Platform:
    host = host_of(url)
    for platform in PLATFORMS:
        if platform.matches(host):
            return platform
    raise UnsupportedURL(f"Not a supported platform: {host or url}")


def by_name(name: str) -> Platform:
    for platform in PLATFORMS:
        if platform.name == name:
            return platform
    raise KeyError(name)


def describe(platform: Platform, kind: str, items: int) -> str:
    """Prose for prompts: "an Instagram reel", "a TikTok photo slideshow (6 slides)"."""
    noun = f"{platform.label} {platform.kind_label(kind).lower()}"
    if kind == "carousel":
        noun += f" ({items} slides)"
    return ("an " if noun[0].lower() in "aeiou" else "a ") + noun
