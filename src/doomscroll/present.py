"""Display helpers shared by the markdown renderer (render.py) and the web export (export.py).

Kept separate so neither output module depends on the other.
"""

from . import config, platforms
from .store import Insight, Vault

ACRONYMS = {"api": "API", "ai": "AI", "ml": "ML", "sql": "SQL", "cdn": "CDN", "ci": "CI", "cd": "CD"}


def plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def title_case(slug: str) -> str:
    return " ".join(ACRONYMS.get(w, w.capitalize()) for w in slug.split("-"))


def post_kind_label(reel) -> str:
    """e.g. "Instagram · Reel", "TikTok · Photo slideshow · 6 slides"."""
    platform = platforms.by_name(reel.platform)
    label = f"{platform.label} · {platform.kind_label(reel.kind)}"
    return label + (f" · {plural(reel.items, 'slide')}" if reel.kind == "carousel" else "")


def related_groups(vault: Vault, groups: dict[str | None, list[Insight]]) -> dict[str, list[str]]:
    """Up to two "See also" links per group: other groups in the topic with similar centroids."""
    centroids = {name: vault.centroid([i.id for i in members if i.id in vault.vectors])
                 for name, members in groups.items()
                 if name is not None and any(i.id in vault.vectors for i in members)}
    related = {}
    for name, c in centroids.items():
        ranked = sorted(((float(c @ other), n) for n, other in centroids.items() if n != name), reverse=True)
        related[name] = [n for sim, n in ranked[:2] if sim >= config.RELATED_THRESHOLD]
    return related
