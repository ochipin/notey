#!/usr/bin/env python3
"""Check the note boxes, written as alerts (`> [!NOTE]` and so on).

Until 2026-12 the theme also had four shortcodes for the same boxes (`info`,
`tips`, `warning`, `danger`). They were removed, so that there is one way to
write a box, and one that other themes and GitHub read as well. This check
builds a small site and reads the generated HTML:

  - each of the five alerts is a box with its color, its icon and its heading;
  - the words after the mark (`> [!WARNING] Before you start`) are the heading;
  - the mark may be written in lower case, and an unknown mark is a note;
  - paragraphs, code, lists, task lists and a shortcode in the text work in a box;
  - a box works in a list item, in a card, in a tab, in a step and in an event
    of a timeline;
  - an ordinary quote stays a quote;
  - the four shortcodes are gone: no file is left, and a page that still uses
    one stops the build with a message that names it.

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
REMOVED = ("info", "tips", "warning", "danger")

# mark: (class of the box, icon, heading when none is written)
KINDS = {
    "NOTE": ("info", "info", "Note"),
    "TIP": ("tips", "tips", "Tip"),
    "IMPORTANT": ("info", "info", "Important"),
    "WARNING": ("warn", "warning", "Warning"),
    "CAUTION": ("danger", "danger", "Danger"),
}

BOX = re.compile(
    r'<aside class="note note--(\w+)">\s*'
    r'<p class="note-title"><span class="icon icon-([\w-]+)" aria-hidden="true"></span>(.*?)</p>\s*'
    r'<div class="note-body">(.*?)</div>\s*</aside>',
    re.S,
)


def quote(text):
    return "".join((">" if line == "" else "> " + line) + "\n" for line in text.split("\n"))


def write(work, name, title, body):
    path = work / "content" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\ntitle: %s\n---\n%s" % (json.dumps(title), body), encoding="utf-8")


def fixture(work):
    config = {
        "baseURL": "https://notey.test/",
        "title": "alerts",
        "theme": THEME.name,
        "themesDir": str(THEME.parent),
        "disableKinds": ["taxonomy", "term", "RSS", "sitemap"],
        "params": {"fonts": {"google": False}},
    }
    (work / "hugo.json").write_text(json.dumps(config), encoding="utf-8")
    write(work, "_index.md", "Home", "Home.\n")

    kinds = "".join("> [!%s]\n> text-of-%s\n\n" % (mark, mark.lower()) for mark in KINDS)
    titled = "".join("> [!%s] Heading of %s\n> text-of-%s\n\n" % (mark, mark.lower(), mark.lower()) for mark in KINDS)
    write(work, "kinds.md", "Kinds", kinds)
    write(work, "titled.md", "Titled", titled)
    write(work, "marks.md", "Marks", "> [!warning]\n> text-of-lower\n\n> [!SOMETHING]\n> text-of-unknown\n\n> text-of-quote\n")

    inside = "\n".join([
        "First paragraph.",
        "",
        "Second paragraph with {{< icon \"search\" >}} in it.",
        "",
        "```sh",
        "echo text-of-code",
        "```",
        "",
        "- item one",
        "- item two",
        "",
        "Tasks:",
        "",
        "- [x] done",
        "- [ ] to do",
    ])
    write(work, "inside.md", "Inside", "> [!NOTE] Things in a box\n" + quote(inside))

    box = "> [!TIP] Heading in %s\n> text-of-%s\n"
    places = "\n".join([
        "- A list item.\n\n" + "".join("  " + line + "\n" for line in (box % ("item", "item")).splitlines()),
        "{{< card title=\"Card\" >}}\n" + box % ("card", "card") + "{{< /card >}}\n",
        "{{< tab title=\"Tab\" >}}\n" + box % ("tab", "tab") + "{{< /tab >}}\n",
        "{{< steps >}}\n1. A step.\n\n" + "".join("   " + line + "\n" for line in (box % ("step", "step")).splitlines()) + "{{< /steps >}}\n",
        "{{< timeline >}}\n{{< event time=\"10:00\" status=\"Resolved\" >}}\n" + box % ("event", "event") + "{{< /event >}}\n{{< /timeline >}}\n",
    ])
    write(work, "places.md", "Places", places)


def page(work, name):
    return (work / "public" / name / "index.html").read_text(encoding="utf-8")


def boxes(html):
    """The generated boxes by the name in their text: (class, icon, heading, body)."""
    found = {}
    for match in BOX.finditer(html):
        name = re.search(r"text-of-([a-z-]+)", match.group(4))
        found[name.group(1) if name else "?"] = match.groups()
    return found


def check_kinds(work):
    checks = 0
    for name, titled in (("kinds", False), ("titled", True)):
        found = boxes(page(work, name))
        assert set(found) == {mark.lower() for mark in KINDS}, "%s: boxes %s" % (name, sorted(found))
        for mark, (box, icon, heading) in KINDS.items():
            got = found[mark.lower()]
            wanted = "Heading of " + mark.lower() if titled else heading
            assert got[:3] == (box, icon, wanted), "%s, %s: %s, not %s" % (name, mark, got[:3], (box, icon, wanted))
            assert "[!" not in got[3], "%s, %s: the mark is left in the text: %s" % (name, mark, got[3])
            checks += 2
    return checks


def check_marks(work):
    html = page(work, "marks")
    found = boxes(html)
    assert found["lower"][:3] == ("warn", "warning", "Warning"), "a mark in lower case: %s" % (found["lower"][:3],)
    assert found["unknown"][:3] == ("info", "info", "Note"), "an unknown mark is a note: %s" % (found["unknown"][:3],)
    assert set(found) == {"lower", "unknown"}, "an ordinary quote is not a box: %s" % sorted(found)
    assert re.search(r"<blockquote>\s*<p>text-of-quote</p>\s*</blockquote>", html), "an ordinary quote stays a quote"
    return 4


def check_inside(work):
    found = boxes(page(work, "inside"))
    assert len(found) == 1, "one box: %s" % sorted(found)
    box, icon, heading, body = next(iter(found.values()))
    assert (box, icon, heading) == ("info", "info", "Things in a box"), (box, icon, heading)
    assert "<p>First paragraph.</p>" in body and "<p>Second paragraph with" in body, "two paragraphs: " + body
    assert 'class="icon icon-search"' in body, "a shortcode in the text: " + body
    assert "text-of-code" in body and "<pre" in body, "code: " + body
    assert re.search(r"<li>item one</li>\s*<li>item two</li>", body), "a list: " + body
    assert body.count('type="checkbox"') == 2 and body.count("checked") == 1, "a task list: " + body
    assert "&gt;" not in body and "[!" not in body, "no quote marks are left in the text: " + body
    return 7


def check_places(work):
    html = page(work, "places")
    found = boxes(html)
    places = ("item", "card", "tab", "step", "event")
    assert set(found) == set(places), "boxes %s" % sorted(found)
    for place in places:
        assert found[place][:3] == ("tips", "tips", "Heading in " + place), "%s: %s" % (place, found[place][:3])
    assert "<blockquote" not in html, "no box is shown as a quote"
    assert re.search(r"<li>\s*<p>A list item\.</p>\s*<aside class=\"note note--tips\">", html), "the box belongs to the list item"
    return len(places) + 2


def check_removed(work):
    checks = 0
    for name in REMOVED:
        for path in ("layouts/_shortcodes/%s.html", "layouts/_partials/shortcodes/blocks/%s.html", "hupongo/shortcodes/%s.yaml", "hupongo/shortcodes/%s.preview.png"):
            assert not (THEME / (path % name)).exists(), "the removed shortcode has a file again: " + path % name
            checks += 1
        broken = Path(str(work) + "-" + name)
        try:
            shutil.copytree(work, broken, ignore=shutil.ignore_patterns("public"))
            write(broken, "old.md", "Old", "{{< %s >}}\ntext\n{{< /%s >}}\n" % (name, name))
            done = subprocess.run([HUGO, "--source", str(broken), "--destination", str(broken / "public")], capture_output=True, text=True)
            out = done.stdout + done.stderr
            assert done.returncode != 0 and '"%s"' % name in out and "old.md" in out, "%s: a page that still uses it must stop the build and name it\n%s" % (name, out)
            checks += 1
        finally:
            shutil.rmtree(broken, ignore_errors=True)
    return checks


def main():
    print(subprocess.check_output([HUGO, "version"], text=True).strip())
    work = Path(tempfile.mkdtemp(prefix="notey-alerts-"))
    try:
        fixture(work)
        built = subprocess.run([HUGO, "--source", str(work), "--destination", str(work / "public"), "--panicOnWarning"], capture_output=True, text=True)
        assert built.returncode == 0, built.stdout + built.stderr
        total = check_kinds(work) + check_marks(work) + check_inside(work) + check_places(work) + check_removed(work)
        print("PASS alerts: %d checks of boxes, headings, contents and the removed shortcodes" % total)
    except BaseException:
        print("kept for inspection:", work)
        raise
    shutil.rmtree(work)
    print("alerts: ok")


if __name__ == "__main__":
    main()
