from types import SimpleNamespace

from doomscroll.dedup import place_tools
from doomscroll.store import Tool, Vault


def tool(name, link="", claim="claim"):
    return SimpleNamespace(name=name, what_it_is="w", category="dev-tools/infra", link=link, why_mentioned=claim)


def vault_with_bun(link=""):
    return Vault([], [], [Tool("bun", "Bun", "Fast JS runtime", "dev-tools/runtimes-and-languages", link, ["p1"], ["fast"])], {})


def test_new_tool_is_created():
    v = Vault([], [], [], {})
    out = place_tools(v, [tool("Roblox Open Cloud API", "https://create.roblox.com")], "p1")
    t = v.tools["roblox-open-cloud-api"]
    assert (t.name, t.sources, t.mentions, t.link) == ("Roblox Open Cloud API", ["p1"], ["claim"], "https://create.roblox.com")
    assert [(o.action, o.target) for o in out] == [("new", "roblox-open-cloud-api")]


def test_same_tool_from_another_post_merges_by_slug():
    v = vault_with_bun()
    out = place_tools(v, [tool("BUN", claim="replaces node")], "p2")
    assert v.tools["bun"].sources == ["p1", "p2"]
    assert v.tools["bun"].mentions == ["fast", "replaces node"]
    assert out[0].action == "merged" and len(v.tools) == 1


def test_same_post_is_not_counted_twice():
    v = vault_with_bun()
    place_tools(v, [tool("Bun", claim="again")], "p1")
    assert v.tools["bun"].sources == ["p1"] and v.tools["bun"].mentions == ["fast"]


def test_missing_link_is_filled_but_existing_link_kept():
    v = vault_with_bun()
    place_tools(v, [tool("Bun", link="https://bun.sh")], "p2")
    assert v.tools["bun"].link == "https://bun.sh"
    place_tools(v, [tool("Bun", link="https://example.com")], "p3")
    assert v.tools["bun"].link == "https://bun.sh"
