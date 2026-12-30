#!/usr/bin/env python3
"""Check a page that uses the whole width, and the parts written for it.

"layout: landing" (2026-12-29) gives a page or a folder the frame of the home
page: no sidebar, title, date, table of contents or previous/next links, only
the text of the page, under the breadcrumbs (2026-12-30; until then the layout
left the breadcrumbs out as well: the page looks like the home page, but it is
not the home page, and nothing else on it tells where it is). With it came a
heading row for `section`
(an icon, a link at its right, and the row as a colored band) and a button at
the bottom right of a `card`. This check builds small sites, in one language at
the root and in two under /docs/, and reads the generated HTML:

  - a page and a folder with the layout get the frame of the home page, and
    every other page keeps its own: the sidebar with the tree and the title.
    A folder with the layout does not list its pages by itself;
  - every page but the home page has the breadcrumbs: the way up, link by
    link, in the language of the reader, and the name of the page at the end.
    On a page with the layout they stand above the text; the home page has
    none, with the layout or without;
  - a `section` without the new arguments is written exactly as before; `icon`
    and `more` add the heading row, `variant="band"` makes it a band, and a
    call-to-action (`variant="cta"`) shows neither;
  - a `card` with `button` shows the button once, after its text; the button
    is the only link of the card, which is no link as a whole (a click opens
    the page only on the button); a card without it is written as before;
  - `button` without `href` stops the build and says so;
  - links (`more`, `href`) lead to the page in the language of the reader.

How the page looks and what a click does is the browser's part:
check-landing.cjs.

Requires Python 3 and Hugo 0.173.0 or later. Set NOTEY_HUGO to select Hugo.
Uses only local files and Python's standard library; no browser or packages.
"""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from html.parser import HTMLParser


THEME = Path(__file__).resolve().parent.parent
HUGO = os.environ.get("NOTEY_HUGO", "hugo")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
MORE = {"ja": "詳しく見る", "en": "Read more"}


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.children, self.data = tag, dict(attrs), parent, [], []

    def classes(self):
        return (self.attrs.get("class") or "").split()

    def walk(self):
        for child in self.children:
            yield child
            yield from child.walk()

    def find(self, tag=None, cls=None):
        return [n for n in self.walk() if (tag is None or n.tag == tag) and (cls is None or cls in n.classes())]

    def one(self, tag=None, cls=None):
        found = self.find(tag, cls)
        assert len(found) == 1, "expected one %s.%s, found %d" % (tag, cls, len(found))
        return found[0]

    def text(self):
        parts = list(self.data)
        for child in self.children:
            parts.append(child.text())
        return re.sub(r"\s+", " ", " ".join(parts)).strip()

    def inside(self, tag):
        node = self.parent
        while node is not None:
            if node.tag == tag:
                return True
            node = node.parent
        return False


class Tree(HTMLParser):
    def __init__(self):
        super().__init__()
        self.root = Node("#root", [], None)
        self.at = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.at)
        self.at.children.append(node)
        if tag not in VOID:
            self.at = node

    def handle_endtag(self, tag):
        node = self.at
        while node is not self.root and node.tag != tag:
            node = node.parent
        if node is not self.root:
            self.at = node.parent

    def handle_data(self, data):
        if data.strip():
            self.at.data.append(data.strip())


def page(file):
    raw = file.read_text(encoding="utf-8")
    assert "ZgotmplZ" not in raw, "%s: ZgotmplZ in the output" % file
    tree = Tree()
    tree.feed(raw)
    return tree.root


def write(work, file, front, body=""):
    path = work / "content" / file
    path.parent.mkdir(parents=True, exist_ok=True)
    # Front matter as JSON: Hugo reads it, and no value needs quoting by hand.
    path.write_text(json.dumps(front, ensure_ascii=False) + "\n" + body, encoding="utf-8")


def section(name, args):
    return "{{< section%s >}}\ntext-of-%s\n{{< /section >}}\n" % (args, name)


def card(name, args, more=""):
    return "{{< card%s >}}\ntext-of-%s%s\n{{< /card >}}\n" % (args, name, more)


# name: arguments. The text of every section is "text-of-" and its name.
SECTIONS = {
    "plain": ' title="Plain **bold**"',
    "untitled": "",
    "icon": ' title="Icon" icon="user"',
    "more": ' title="More" more="/guide/first/"',
    "icon-only": ' icon="lock"',
    "band": ' title="Band" icon="database" variant="band" more="/guide/first/#part" moreText="See the limits"',
    "band-bare": ' title="Band bare" variant="band"',
    "band-empty": ' variant="band"',
    "cta": ' title="Cta" variant="cta" icon="user" more="/guide/first/"',
    "unknown": ' title="Unknown" variant="other"',
}

# name: (arguments, a link in the text, the classes of an ordinary card, button expected)
CARDS = {
    "action": (' title="Action" icon="user-add" href="/guide/first/" button="Apply"', False, "card card--action card--action-icon", True),
    "action-inner": (' title="Inner" icon="lock" href="/guide/first/" button="Apply"', True, "card card--action card--action-icon", True),
    "action-no-icon": (' title="No icon" href="/guide/first/" button="Apply"', False, "card card--action", True),
    "action-bare": (' href="/guide/first/" button="Apply"', False, "card card--action", True),
    "action-wide": (' title="Wide" icon="mail" link="/guide/first/" button="Apply" wide=true', False, "card card--wide card--action card--action-icon", True),
    "linked": (' title="Linked" icon="book" href="/guide/first/"', True, "card card--link", False),
    "plain": (' title="Plain" icon="book"', False, "card", False),
}


def body():
    sections = "".join(section(name, args) for name, args in SECTIONS.items())
    cards = "".join(card(name, args, "\n\n[inner of %s](/guide/second/)" % name if inner else "") for name, (args, inner, _, _) in CARDS.items())
    return sections + "{{< card-grid >}}\n" + cards + "{{< /card-grid >}}\n" + '{{< card-grid variant="feature" >}}\n' + cards + "{{< /card-grid >}}\n"


def fixture(work, languages):
    config = {
        "baseURL": "https://notey.test" + ("/docs/" if len(languages) > 1 else "/"),
        "title": "landing",
        "theme": THEME.name,
        "themesDir": str(THEME.parent),
        "defaultContentLanguage": "ja",
        "defaultContentLanguageInSubdir": len(languages) > 1,
        "languages": {lang: {"locale": "ja-JP" if lang == "ja" else "en-US"} for lang in languages},
        "disableKinds": ["taxonomy", "term", "RSS", "sitemap"],
        "params": {"fonts": {"google": False}},
    }
    (work / "hugo.json").write_text(json.dumps(config), encoding="utf-8")
    for lang in languages:
        suffix = "" if lang == "ja" else "." + lang
        mark = "" if lang == "ja" else " " + lang
        # In two languages the home page says "layout: landing" as well: it stays the home page.
        home = {"title": "Home" + mark}
        if len(languages) > 1:
            home["layout"] = "landing"
        write(work, "_index%s.md" % suffix, home, "Home text.\n")
        write(work, "guide/_index%s.md" % suffix, {"title": "Guide" + mark, "weight": 1}, "Guide text.\n")
        write(work, "guide/first%s.md" % suffix, {"title": "First" + mark, "weight": 1}, "## Part\n\nFirst text.\n")
        write(work, "guide/second%s.md" % suffix, {"title": "Second" + mark, "weight": 3}, "## Part\n\nSecond text.\n")
        # A page with the layout, between two ordinary pages.
        write(work, "guide/menu%s.md" % suffix, {"title": "Menu" + mark, "weight": 2, "layout": "landing", "description": "About the menu."},
              "# Menu written in the text\n\n## A heading for a table of contents\n\n" + body())
        # A folder with the layout, and a page in it.
        write(work, "portal/_index%s.md" % suffix, {"title": "Portal" + mark, "weight": 2, "layout": "landing"}, "Portal text.\n")
        write(work, "portal/child%s.md" % suffix, {"title": "Child of portal" + mark}, "## Part\n\nChild text.\n")
        # The same parts on an ordinary page.
        write(work, "guide/parts%s.md" % suffix, {"title": "Parts" + mark, "weight": 4}, body())


def by_text(nodes):
    found = {}
    for node in nodes:
        name = re.search(r"text-of-([a-z-]+)", node.text())
        if name:
            found.setdefault(name.group(1), []).append(node)
    return found


def check_crumbs(root, landing, trail, about):
    """The breadcrumbs. `trail` is the way to the page: (name, address) of every folder above it, then the name of
    the page itself; None for the home page, which has none."""
    found = root.find("nav", "crumbs")
    if trail is None:
        assert not found, "the home page has no breadcrumbs" + about
        return 1
    assert len(found) == 1, "one nav.crumbs, found %d%s" % (len(found), about)
    nav = found[0]
    assert nav.attrs.get("aria-label"), "the breadcrumbs have a name" + about
    items = nav.one("ol").find("li")
    # The first item is the home page (an icon, and its name for a screen reader), the last the page itself.
    home, above, here = items[0], items[1:-1], items[-1]
    assert home.one("a").attrs["href"] == trail[0] and home.one("span", "icon-home") and home.text(), "the home page in the breadcrumbs" + about
    got = [(li.text(), li.one("a").attrs["href"]) for li in above]
    assert got == trail[1:-1], "the way to the page is %s, not %s%s" % (got, trail[1:-1], about)
    assert here.attrs.get("aria-current") == "page" and not here.find("a") and here.text() == trail[-1], "the page in the breadcrumbs is %s%s" % (here.text(), about)
    if landing:
        # Above the text, inside the frame that sets the width: they start where the text starts.
        lp = root.one("div", "lp")
        assert nav.parent is lp and lp.children.index(nav) < lp.children.index(lp.one("div", "lp-content")), "the breadcrumbs stand above the text" + about
    else:
        assert not root.find("div", "lp") and nav.inside("article"), "the breadcrumbs of an ordinary page" + about
    return 6


def check_frame(root, kind, landing, trail, about):
    """The frame of a page: that of the home page, or the sidebar with the tree and the title."""
    body = root.one("body")
    assert body.classes() == [kind] + (["landing"] if landing else []), "the classes of the body are %s%s" % (body.classes(), about)
    plain = landing or kind == "home"
    shell = root.one("div", "shell")
    assert ("shell--plain" in shell.classes()) == plain, "the frame" + about
    sidebar = root.one("aside", "sidebar")
    assert ("sidebar--mobile-only" in sidebar.classes()) == plain, "the sidebar" + about
    assert bool(root.find("ul", "tree")) == (not plain), "the tree of the section" + about
    for cls, tag in (("doc-title", "h1"), ("doc", "article")):
        assert bool(root.find(tag, cls)) == (not plain), "%s.%s%s" % (tag, cls, about)
    checks = check_crumbs(root, landing, trail, about)
    if plain:
        for cls in ("toc-col", "toc-inline", "pager", "page-meta", "doc-lead"):
            assert not root.find(None, cls), "no .%s%s" % (cls, about)
        root.one("div", "lp").one("div", "lp-content")
    root.one("footer", "foot")
    return 7 + checks + (6 if plain else 0)


def check_sections(root, lang, prefix, about):
    sections = by_text(root.find("section"))
    assert set(sections) == set(SECTIONS), "sections %s%s" % (sorted(sections), about)
    checks = 0

    def parts(name):
        node = sections[name][0]
        heads = node.find("div", "lp-head")
        return node, heads, node.find("h2"), node.find("span", "lp-head-icon"), node.find("a", "lp-head-more")

    # Without the new arguments: the heading alone, a child of the section, as before.
    for name, title in (("plain", "Plain bold"), ("unknown", "Unknown"), ("untitled", None)):
        node, heads, h2, icons, mores = parts(name)
        assert node.classes() == ["lp-section"] and not heads and not icons and not mores, name + about
        assert [h.text() for h in h2] == ([title] if title else []), name + about
        assert all(h.parent is node and h.classes() == ["lp-h2"] for h in h2), name + about
        checks += 3
    assert sections["plain"][0].one("h2").find("strong"), "Markdown in the title" + about

    # icon, more: the heading row.
    node, heads, h2, icons, mores = parts("icon")
    assert node.classes() == ["lp-section"] and len(heads) == 1 and heads[0].classes() == ["lp-head"], "icon" + about
    assert icons[0].classes() == ["lp-head-icon", "icon", "icon-user"] and icons[0].attrs.get("aria-hidden") == "true", "icon" + about
    assert h2[0].parent is heads[0] and h2[0].text() == "Icon" and not mores, "icon" + about
    node, heads, h2, icons, mores = parts("more")
    assert len(heads) == 1 and not icons and len(mores) == 1, "more" + about
    assert mores[0].attrs["href"] == prefix + "/guide/first/", "more leads to %s%s" % (mores[0].attrs["href"], about)
    assert mores[0].text() == MORE[lang] and mores[0].one("span", "icon-arrow-right"), "the words of more: %s%s" % (mores[0].text(), about)
    node, heads, h2, icons, mores = parts("icon-only")
    assert len(heads) == 1 and len(icons) == 1 and not h2 and not mores, "icon-only" + about
    checks += 7

    # band: the same row as a band.
    node, heads, h2, icons, mores = parts("band")
    assert node.classes() == ["lp-section", "lp-section--band"], "band" + about
    assert len(heads) == 1 and heads[0].classes() == ["lp-head", "lp-head--band"], "band" + about
    assert [c.tag for c in heads[0].children] == ["span", "h2", "a"], "the order in the band" + about
    assert "icon-database" in icons[0].classes() and h2[0].text() == "Band", "band" + about
    assert mores[0].attrs["href"] == prefix + "/guide/first/#part" and mores[0].text() == "See the limits", "band more" + about
    node, heads, h2, icons, mores = parts("band-bare")
    assert node.classes() == ["lp-section", "lp-section--band"] and len(heads) == 1 and h2[0].text() == "Band bare" and not icons and not mores, "band-bare" + about
    node, heads, h2, icons, mores = parts("band-empty")
    assert node.classes() == ["lp-section", "lp-section--band"] and not heads and not h2, "a band without anything to show has no row" + about
    checks += 7

    # cta: neither the icon nor the link.
    node, heads, h2, icons, mores = parts("cta")
    assert node.classes() == ["lp-cta"] and not heads and not icons and not mores and h2[0].text() == "Cta" and h2[0].parent is node, "cta" + about
    assert not node.find("span", "icon"), "cta" + about
    return checks + 2


def check_cards(root, prefix, about):
    checks = 0
    for feature, grid in ((False, "cards"), (True, "lp-features")):
        boxes = by_text(root.one("div", grid).find("article"))
        assert set(boxes) == set(CARDS), "cards %s%s" % (sorted(boxes), about)
        for name, (args, inner, classes, button) in CARDS.items():
            node, here = boxes[name][0], " (%s, %s)%s" % (grid, name, about)
            wanted = classes.split()
            if feature:
                swap = {"card": "lp-feature", "card--link": "lp-feature--link", "card--action": "lp-feature--action"}
                wanted = [swap.get(c, c) for c in wanted if c != "card--action-icon"]
            assert node.classes() == wanted, "the classes are %s, not %s%s" % (node.classes(), wanted, here)
            feet = node.find("span", "card-foot")
            assert len(feet) == (1 if button else 0), "the button" + here
            links = node.find("a")
            assert not any(a.inside("a") for a in links), "no link inside a link" + here
            covers = [a for a in links if "card-cover" in a.classes()]
            # The card is a link as a whole only without a button: with one, the button is its link.
            assert len(covers) == (0 if name == "plain" or button else 1), "the link of the card" + here
            assert len(links) == len(covers) + (1 if inner else 0) + (1 if button else 0), "the links are %s%s" % ([a.attrs.get("href") for a in links], here)
            if covers:
                assert covers[0].attrs["href"] == prefix + "/guide/first/", "the card leads to %s%s" % (covers[0].attrs["href"], here)
            checks += 5
            if not button:
                continue
            foot = feet[0]
            assert foot.parent is node and node.children.index(foot) > node.children.index(node.one("div", "card-body" if not feature else "lp-feature-body")), "the button comes after the text" + here
            btn = foot.one("a", "btn")
            assert btn.classes() == ["btn", "card-btn"] and btn.text() == "Apply", "the button says %s%s" % (btn.text(), here)
            assert btn.one("span", "icon-arrow-right").attrs.get("aria-hidden") == "true", "the arrow" + here
            assert btn.attrs["href"] == prefix + "/guide/first/", "the button leads to %s%s" % (btn.attrs["href"], here)
            assert not foot.inside("a") and foot.find("a") == [btn] and not foot.find("button"), "the button is one link" + here
            # Buttons often say the same on every card: the title tells a reader of the links which is which.
            title = re.search(r'title="([^"]*)"', args)
            assert btn.attrs.get("aria-label") == ("Apply: " + title.group(1) if title else None), "the name of the button is %s%s" % (btn.attrs.get("aria-label"), here)
            checks += 6
    return checks


def build(work):
    return subprocess.run([HUGO, "--source", str(work), "--destination", str(work / "public"), "--panicOnWarning"], capture_output=True, text=True)


def check_site(languages):
    work = Path(tempfile.mkdtemp(prefix="notey-landing-"))
    checks = 0
    try:
        fixture(work, languages)
        built = build(work)
        assert built.returncode == 0, built.stdout + built.stderr
        many = len(languages) > 1
        for lang in languages:
            base = work / "public" / (lang if many else "")
            prefix = ("/docs/" + lang) if many else ""
            about = " (%s, %s)" % ("two languages" if many else "one language", lang)

            # The frames, and the breadcrumbs: the home page of the language, the folders above, the page.
            mark = "" if lang == "ja" else " " + lang
            top = prefix + "/"
            guide, gate = ("Guide" + mark, prefix + "/guide/"), ("Portal" + mark, prefix + "/portal/")
            menu = page(base / "guide" / "menu" / "index.html")
            checks += check_frame(menu, "page", True, [top, guide, "Menu" + mark], about + " menu")
            checks += check_frame(page(base / "portal" / "index.html"), "section", True, [top, "Portal" + mark], about + " portal")
            checks += check_frame(page(base / "index.html"), "home", many, None, about + " home")
            for file, kind, trail in (("guide/first", "page", [top, guide, "First" + mark]), ("guide/parts", "page", [top, guide, "Parts" + mark]),
                                      ("guide", "section", [top, "Guide" + mark]), ("portal/child", "page", [top, gate, "Child of portal" + mark])):
                checks += check_frame(page(base / file / "index.html"), kind, False, trail, about + " " + file)

            # The page with the layout shows its text; of its front matter, only the title, in the breadcrumbs.
            main = menu.one("main")
            assert main.one("h1").text() == "Menu written in the text", "the title is the one in the text" + about
            assert "About the menu." not in main.text(), "the description is not shown" + about
            assert menu.one("title").text().startswith("Menu"), "the title of the window" + about
            # A folder with the layout does not list its pages by itself.
            portal = page(base / "portal" / "index.html").one("main")
            assert "Portal text." in portal.text() and "Child of portal" not in portal.text() and not portal.find("div", "cards"), "the folder lists nothing" + about
            # The page stays in the tree and in the reading order of its section.
            first = page(base / "guide" / "first" / "index.html")
            tree = [a.attrs.get("href") for a in first.one("ul", "tree").find("a")]
            assert prefix + "/guide/menu/" in tree, "the tree of the section lists the page: %s%s" % (tree, about)
            assert first.one("nav", "pager").one("a", "pager-card--next").attrs["href"] == prefix + "/guide/menu/", "the next page" + about
            checks += 6

            # The parts, on the page with the layout and on an ordinary page.
            for file in ("guide/menu", "guide/parts"):
                root = page(base / file / "index.html")
                checks += check_sections(root, lang, prefix, about + " " + file)
                checks += check_cards(root, prefix, about + " " + file)

        # The styles are part of the theme's one stylesheet.
        css = "".join(f.read_text(encoding="utf-8") for f in (work / "public").rglob("*.css"))
        for rule in (".landing .main", ".lp-head--band", ".lp-section--band", ".card--action-icon", ".card-foot", ".card-btn"):
            assert rule in css, "the stylesheet has no %s" % rule
            checks += 1
        # The place of the breadcrumbs on a page with the layout (written with or without spaces around ">").
        assert re.search(r"\.lp\s*>\s*\.crumbs", css), "the stylesheet has no .lp > .crumbs"
        checks += 1
    except BaseException:
        print("kept for inspection:", work)
        raise
    shutil.rmtree(work)
    return checks


def check_mistake():
    """button without href: the build stops and names the mistake and its place."""
    work = Path(tempfile.mkdtemp(prefix="notey-landing-"))
    try:
        fixture(work, ["ja"])
        write(work, "guide/mistake.md", {"title": "Mistake"}, card("mistake", ' title="No page" button="Apply"'))
        built = build(work)
        out = built.stdout + built.stderr
        assert built.returncode != 0, "a button without href must stop the build"
        assert "card: button needs href" in out and "mistake.md" in out, out
    except BaseException:
        print("kept for inspection:", work)
        raise
    shutil.rmtree(work)
    return 2


def main():
    print(subprocess.check_output([HUGO, "version"], text=True).strip())
    total = check_site(["ja"]) + check_site(["ja", "en"]) + check_mistake()
    print("PASS landing: %d checks of frames, sections and cards" % total)
    print("landing: ok")


if __name__ == "__main__":
    main()
