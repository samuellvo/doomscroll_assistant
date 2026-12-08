from types import SimpleNamespace

import pytest

from doomscroll import platforms
from doomscroll.fetch import Media
from doomscroll.platforms import UnsupportedURL, describe, for_url


def media(id, url, kind="video", items=1):
    return Media(id=id, url=url, kind=kind, items=[SimpleNamespace()] * items, author="a", caption="")


@pytest.mark.parametrize("url,name", [
    ("https://www.instagram.com/reel/ABC/", "instagram"),
    ("https://instagram.com/p/ABC/?igsh=x", "instagram"),
    ("https://m.instagram.com/reel/ABC/", "instagram"),
    ("https://www.tiktok.com/@dev/video/7351234567890123456", "tiktok"),
    ("https://vm.tiktok.com/ZMabc123/", "tiktok"),
    ("https://vt.tiktok.com/ZSabc123/", "tiktok"),
])
def test_routes_urls_to_their_platform(url, name):
    assert for_url(url).name == name


@pytest.mark.parametrize("url", [
    "https://example.com/reel/ABC/",
    "https://instagram.com.evil.example/reel/ABC/",  # lookalike host
    "https://nottiktok.com/@a/video/1",
    "not a url",
])
def test_rejects_other_sites(url):
    with pytest.raises(UnsupportedURL):
        for_url(url)


@pytest.mark.parametrize("url,post_id", [
    ("https://www.instagram.com/reel/DAbC_12-x/?igsh=abc", "DAbC_12-x"),
    ("https://instagram.com/reels/XYZ123/", "XYZ123"),
    ("https://www.instagram.com/someuser/reel/XYZ123/", "XYZ123"),
    ("https://www.instagram.com/p/POST1/", "POST1"),
    ("https://www.tiktok.com/@dev.tips/video/7351234567890123456?is_from_webapp=1", "tt-7351234567890123456"),
    ("https://www.tiktok.com/@dev/photo/7351234567890123456", "tt-7351234567890123456"),
    ("https://vm.tiktok.com/ZMabc123/", None),  # short link: only known after download
])
def test_post_id_without_network(url, post_id):
    assert for_url(url).post_id(url) == post_id


@pytest.mark.parametrize("kind,path", [("video", "reel"), ("image", "p"), ("carousel", "p")])
def test_instagram_identify_strips_share_tokens(kind, path):
    m = media("ABC", "https://www.instagram.com/p/ABC/?igsh=tok&stkn=tok", kind)
    assert platforms.by_name("instagram").identify(m) == ("ABC", f"https://www.instagram.com/{path}/ABC/")


@pytest.mark.parametrize("kind,path", [("video", "video"), ("carousel", "photo")])
def test_tiktok_identify_namespaces_id_and_keeps_handle(kind, path):
    m = media("7351234567890123456", "https://www.tiktok.com/@dev.tips/video/7351234567890123456?_r=1", kind)
    assert platforms.by_name("tiktok").identify(m) == (
        "tt-7351234567890123456", f"https://www.tiktok.com/@dev.tips/{path}/7351234567890123456")


def test_existing_instagram_ids_are_unchanged():
    # Records saved before adapters existed use bare shortcodes; they must still match.
    assert for_url("https://www.instagram.com/reel/Dd4_kY-StGS/").post_id("https://www.instagram.com/reel/Dd4_kY-StGS/") == "Dd4_kY-StGS"


@pytest.mark.parametrize("name,kind,items,text", [
    ("instagram", "video", 1, "an Instagram reel"),
    ("instagram", "carousel", 5, "an Instagram carousel (5 slides)"),
    ("tiktok", "video", 1, "a TikTok video"),
    ("tiktok", "carousel", 6, "a TikTok photo slideshow (6 slides)"),
])
def test_describe_for_prompts(name, kind, items, text):
    assert describe(platforms.by_name(name), kind, items) == text
