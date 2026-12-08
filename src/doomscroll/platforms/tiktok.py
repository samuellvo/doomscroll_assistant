"""TikTok: videos (/video/) and photo-mode slideshows (/photo/)."""

import re

from ..fetch import Media

# Full links carry the numeric ID; short share links (vm./vt.tiktok.com, tiktok.com/t/...)
# don't, so those are identified after yt-dlp follows the redirect.
POST = re.compile(r"tiktok\.com/@[^/?#]*/(?:video|photo)/(\d+)")
KIND_LABELS = {"video": "Video", "image": "Photo", "carousel": "Photo slideshow"}


class TikTok:
    name = "tiktok"
    label = "TikTok"

    def matches(self, host: str) -> bool:
        return host == "tiktok.com" or host.endswith(".tiktok.com")

    @staticmethod
    def vault_id(native_id: str) -> str:
        # Namespaced so numeric TikTok IDs can never collide with another platform's IDs.
        return f"tt-{native_id}"

    def post_id(self, url: str) -> str | None:
        m = POST.search(url)
        return self.vault_id(m.group(1)) if m else None

    def identify(self, media: Media) -> tuple[str, str]:
        m = POST.search(media.url)
        handle = m.group(0).split("/")[1] if m else "@"
        path = "video" if media.kind == "video" else "photo"
        return self.vault_id(media.id), f"https://www.tiktok.com/{handle}/{path}/{media.id}"

    def kind_label(self, kind: str) -> str:
        return KIND_LABELS.get(kind, kind.title())


TIKTOK = TikTok()
