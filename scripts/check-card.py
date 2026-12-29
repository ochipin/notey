#!/usr/bin/env python3
"""Check the card shortcode: an icon is shown only when the page asks for one.

Until 2026-12 a card without `icon` showed the `tips` icon (a rocket), so a
card without an icon could not be written. This check builds a small site and
reads the generated HTML:

  - a card without `icon` has no icon, as an ordinary card, as a card for the
    home page (`variant="feature"`) and as a link;
  - a card without `icon` and without `title` has no heading row at all;
  - a card with `icon` shows that icon, also `icon="tips"`;
  - the title and the text are unchanged by all this.

It also builds cards with several badges and icons in one line of their text.
Hugo puts the white space that stands before a shortcode without inner text in
front of every further line that the shortcode prints, when nothing else stands
before it on its line or since the shortcode before it. Until 2026-12-29 the
second of two badges with a space between them was therefore not recognized as
a part of the card: it stayed in the Markdown as raw HTML between two comments,
and with Goldmark's default (unsafe=false) Hugo dropped it with a warning. The
site of this check uses that default and stops at warnings; every badge and
icon must stand in its line, and nothing of the marks may be left.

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


THEME = Path(__file__).resolve().parent.parent
HUGO = os.environ.get("NOTEY_HUGO", "hugo")

# name: (arguments, icon expected, title expected). The text of every card is "text-of-" and its name.
CARDS = {
    "bare": ("", None, None),
    "titled": (' title="Title"', None, "Title"),
    "icon-only": (' icon="book"', "book", None),
    "both": (' title="Title" icon="book"', "book", "Title"),
    "tips": (' title="Title" icon="tips"', "tips", "Title"),
    "empty-icon": (' title="Title" icon=""', None, "Title"),
    "link": (' title="Title" href="/"', None, "Title"),
    "link-icon": (' title="Title" icon="search" href="/"', "search", "Title"),
}


def card(name, args):
    return "{{< card%s >}}\ntext-of-%s\n{{< /card >}}\n" % (args, name)


def write(work, name, title, body):
    path = work / "content" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\ntitle: %s\n---\n%s" % (json.dumps(title), body), encoding="utf-8")


def fixture(work):
    config = {
        "baseURL": "https://notey.test/",
        "title": "card",
        "theme": THEME.name,
        "themesDir": str(THEME.parent),
        "disableKinds": ["taxonomy", "term", "RSS", "sitemap"],
        "params": {"fonts": {"google": False}},
    }
    (work / "hugo.json").write_text(json.dumps(config), encoding="utf-8")
    cards = "".join(card(name, args) for name, (args, _, _) in CARDS.items())
    write(work, "_index.md", "Home", "Home.\n")
    write(work, "plain.md", "Plain", cards)
    write(work, "grid.md", "Grid", "{{< card-grid >}}\n" + cards + "{{< /card-grid >}}\n")
    write(work, "feature.md", "Feature", '{{< card-grid variant="feature" >}}\n' + cards + "{{< /card-grid >}}\n")
    inline = "".join("{{< card title=\"Title\" >}}\n%s\n{{< /card >}}\n" % text for text, _ in INLINE.values())
    write(work, "inline.md", "Inline", "{{< card-grid >}}\n" + inline + "{{< /card-grid >}}\n")


# Several shortcodes without inner text in one line of a card: name: (text, classes expected in the line, in order).
INLINE = {
    "two-badges": ('text-of-two-badges {{< badge text="X" >}} {{< badge text="Y" kind="new" >}}', ["badge badge--default", "badge badge--new"]),
    "three-badges": ('{{< badge "X" >}} {{< badge "Y" >}} {{< badge "Z" >}} text-of-three-badges', ["badge badge--default"] * 3),
    "same-badges": ('text-of-same-badges {{< badge "X" >}} {{< badge "X" >}}', ["badge badge--default"] * 2),
    "touching": ('text-of-touching {{< badge "X" >}}{{< badge "Y" >}}', ["badge badge--default"] * 2),
    "dollar": ('text-of-dollar {{< badge "$1" >}} {{< badge "a$0b" >}}', ["badge badge--default"] * 2),
    "icons": ('text-of-icons {{< icon name="book" >}} {{< icon name="search" >}}', ["icon icon-book", "icon icon-search"]),
    "mixed": ('text-of-mixed {{< icon name="book" >}} {{< badge "X" >}} and {{< badge "Y" >}}', ["icon icon-book", "badge badge--default", "badge badge--default"]),
    "list": ('- text-of-list\n  {{< icon name="book" >}} {{< badge "X" >}}', ["icon icon-book", "badge badge--default"]),
}


def check_inline(work):
    """Badges and icons beside each other are parts of the card's text, also after a space."""
    html = (work / "public" / "inline" / "index.html").read_text(encoding="utf-8")
    for left in ("notey-child", "NOTEYCHILD", "raw HTML omitted"):
        assert left not in html, "%s is left in the page" % left
    cards, checks = cards_of(html), 0
    assert set(cards) == set(INLINE), "inline: cards %s" % sorted(cards)
    for name, (_, wanted) in INLINE.items():
        source = cards[name]
        line = re.search(r"<(p|li)>(?:(?!</\1>).)*text-of-%s(?:(?!</\1>).)*</\1>" % name, source, re.S)
        assert line, "the line of the text (%s): %s" % (name, source)
        found = re.findall(r'<span class="((?:badge|icon)[^"]*)"', line.group(0))
        assert found == wanted, "the line holds %s, not %s (%s): %s" % (found, wanted, name, source)
        checks += 2
    assert ">$1<" in cards["dollar"] and ">a$0b<" in cards["dollar"], "the text of a badge is kept as written: " + cards["dollar"]
    return checks + 2


def cards_of(html):
    """The generated cards by name: the HTML from the opening tag to the closing one."""
    found = {}
    for match in re.finditer(r'<(article|a) class="(?:card|lp-feature)\b[^>]*>(.*?)</\1>', html, re.S):
        name = re.search(r"text-of-([a-z-]+)", match.group(2))
        if name:
            found[name.group(1)] = match.group(0)
    return found


def check_page(work, page, feature):
    html = (work / "public" / page / "index.html").read_text(encoding="utf-8")
    cards, checks = cards_of(html), 0
    assert set(cards) == set(CARDS), "%s: cards %s" % (page, sorted(cards))
    for name, (_, icon, title) in CARDS.items():
        source, about = cards[name], " (%s, %s): %s" % (page, name, cards[name])
        icons = re.findall(r'class="((?:lp-feature-icon )?icon icon-[\w-]+)"', source)
        wanted = [("lp-feature-icon " if feature else "") + "icon icon-" + icon] if icon else []
        assert icons == wanted, "the icon is %s, not %s%s" % (icons, wanted, about)
        # The title of a card that is a link is that link (see check-card-links.cjs): read the text of the title.
        found = re.findall(r"<h3>(.*?)</h3>" if feature else r'<(?:span|a) class="card-title\b[^>]*>(.*?)</(?:span|a)>', source)
        titles = [re.sub(r"<[^>]+>", "", item) for item in found]
        assert titles == ([title] if title else []), "the title is %s%s" % (titles, about)
        if not feature:
            assert ("card-head" in source) == bool(icon or title), "a heading row only when there is something to show" + about
        assert ("href=" in source) == name.startswith("link"), "a link only when asked for" + about
        assert "text-of-" + name in source, "the text" + about
        checks += 5
    return checks


def main():
    print(subprocess.check_output([HUGO, "version"], text=True).strip())
    work = Path(tempfile.mkdtemp(prefix="notey-card-"))
    try:
        fixture(work)
        built = subprocess.run([HUGO, "--source", str(work), "--destination", str(work / "public"), "--panicOnWarning"], capture_output=True, text=True)
        assert built.returncode == 0, built.stdout + built.stderr
        total = sum(check_page(work, page, feature) for page, feature in (("plain", False), ("grid", False), ("feature", True)))
        print("PASS card: %d checks of icons, titles and heading rows" % total)
        print("PASS card: %d checks of badges and icons in one line" % check_inline(work))
    except BaseException:
        print("kept for inspection:", work)
        raise
    shutil.rmtree(work)
    print("card: ok")


if __name__ == "__main__":
    main()
