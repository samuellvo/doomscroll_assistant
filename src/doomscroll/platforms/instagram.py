"""Instagram: reels (/reel/), image posts and carousels (/p/)."""

import re

from ..fetch import Media

SHORTCODE = re.compile(r"instagram\.com/(?:[^/]+/)?(?:reels?|p|tv)/([A-Za-z0-9_-]+)")
# Instagram calls its short videos reels, and links them under /reel/.
KIND_LABELS = {"video": "Reel", "image": "Image", "carousel": "Carousel"}


class Instagram:
    name = "instagram"
    label = "Instagram"

    def matches(self, host: str) -> bool:
        return host == "instagram.com"

    def post_id(self, url: str) -> str | None:
        # Shortcodes are used as vault IDs unprefixed, so existing records keep their IDs.
        m = SHORTCODE.search(url)
        return m.group(1) if m else None

    def canonical_url(self, post_id: str, kind: str) -> str:
        # Share links carry tokens (igsh, stkn) that can identify the sharer; never store them.
        return f"https://www.instagram.com/{'reel' if kind == 'video' else 'p'}/{post_id}/"

    def identify(self, media: Media) -> tuple[str, str]:
        return media.id, self.canonical_url(media.id, media.kind)

    def kind_label(self, kind: str) -> str:
        return KIND_LABELS.get(kind, kind.title())


INSTAGRAM = Instagram()
