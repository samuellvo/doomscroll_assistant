"""One post URL in, updated vault out."""

import tempfile
from pathlib import Path

from . import config, fetch, gemini, platforms
from .dedup import Candidate, Outcome, place_insights
from .store import ReelRecord, Tool, Vault, slugify


def _read(path: Path) -> str:
    return path.read_text() if path.exists() else "(none)"


def process(url: str, note: str = "") -> list[Outcome] | None:
    """Returns None if the post was already processed. Raises UnsupportedURL for other sites."""
    platform = platforms.for_url(url)
    vault = Vault.load()
    known = platform.post_id(url)
    if known and known in vault.reels:
        return None

    with tempfile.TemporaryDirectory() as tmp:
        reel = fetch.download(url, Path(tmp))
        post_id, link = platform.identify(reel)
        if post_id in vault.reels:  # short links are only identifiable after download
            return None
        analysis = gemini.analyze_post(
            [item.path for item in reel.items],
            platforms.describe(platform, reel.kind, len(reel.items)), reel.caption,
            _read(config.TAXONOMY_FILE), _read(config.FEEDBACK_FILE),
        )

    candidates = [Candidate(i.text, i.kind.value, i.topic) for i in analysis.insights]
    vectors = gemini.embed([c.text for c in candidates])
    outcomes = place_insights(vault, candidates, vectors, post_id, gemini.judge_pairs)

    for t in analysis.tools:
        slug = slugify(t.name)
        if slug in vault.tools:
            existing = vault.tools[slug]
            if post_id not in existing.sources:
                existing.sources.append(post_id)
                existing.mentions.append(t.why_mentioned)
            existing.link = existing.link or t.link
        else:
            vault.tools[slug] = Tool(
                id=slug, name=t.name, what_it_is=t.what_it_is, category=t.category,
                link=t.link, sources=[post_id], mentions=[t.why_mentioned],
            )

    vault.reels[post_id] = ReelRecord(
        id=post_id, url=link, author=reel.author, title=analysis.title,
        summary=analysis.summary, transcript=analysis.transcript, caption=reel.caption,
        confidence=analysis.confidence, note=note, kind=reel.kind, items=len(reel.items),
        platform=platform.name,
    )
    vault.save()
    return outcomes
