#!/usr/bin/env python3
"""Check the timeline and event shortcodes: order, the newest event, colors and folding.

A timeline holds events, each with a time, a status and a text. This check
builds small sites and reads the generated HTML:

  - the events are shown newest first, whether they were written oldest first,
    newest first or in no order, and the numbers of the time are compared as
    numbers ("9:05" is before "10:00", "12/24 23:50" before "12/25 0:10");
  - of two events with the same time, the one written nearer to the newest end
    comes first;
  - times that are not written the same way cannot be ordered: the events stay
    as written and Hugo warns; sort=false keeps the written order silently;
  - the first event is marked as the newest, the others are folded into a
    <details> with their count, and open=true shows them all;
  - the color follows kind (the names of the note boxes), else the status
    word, else it is plain; a kind that does not exist stops the build;
  - time and status are written as text, not as HTML, and the text of an event
    is Markdown, with code and other shortcodes;
  - an event outside a timeline is shown on its own, and a timeline works
    inside another shortcode;
  - showing the page's summary elsewhere does not add the events twice.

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

WORDS = {
    "ja": {"latest": "最新", "show": "これまでの経過（%d 件）を表示", "hide": "これまでの経過を隠す"},
    "en": {"latest": "Latest", "show": "Show earlier updates (%d)", "hide": "Hide earlier updates"},
}
KINDS = {"info", "tips", "warning", "danger", "plain"}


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
    body = raw[raw.index("<body"):]
    for left in ("notey-child", "NOTEYCHILD", "NOTEYLITERAL"):
        assert left not in body, "%s: %s is left in the output" % (file, left)
    tree = Tree()
    tree.feed(raw)
    return tree.root


def write(work, file, front, body=""):
    path = work / "content" / file
    path.parent.mkdir(parents=True, exist_ok=True)
    # Front matter as JSON: Hugo reads it, and no value needs quoting by hand.
    path.write_text(json.dumps(front, ensure_ascii=False) + "\n" + body, encoding="utf-8")


def event(time=None, status=None, kind=None, body="Text."):
    args = "".join(' %s="%s"' % (k, v) for k, v in (("time", time), ("status", status), ("kind", kind)) if v is not None)
    return "{{< event%s >}}\n%s\n{{< /event >}}\n" % (args, body)


def timeline(events, args=""):
    return "{{< timeline%s >}}\n%s{{< /timeline >}}\n" % (args, "".join(events))


def section(name, source):
    # Every case sits in a block of its own, found by its id.
    return '<div id="%s">\n\n%s\n</div>\n\n' % (name, source)


# The cases of one page: name -> (source, the times in the order they must be shown).
# A time of None means: do not compare the times of this case.
ORDER = {
    "oldest-first": (timeline([event("10:52"), event("11:10"), event("11:50"), event("12:40")]), ["12:40", "11:50", "11:10", "10:52"]),
    "newest-first": (timeline([event("12:40"), event("11:50"), event("11:10"), event("10:52")]), ["12:40", "11:50", "11:10", "10:52"]),
    # Numbers, not letters: as text "9:05" would be after "10:00" and "12/25 0:10" after "12/25 10:00".
    "numbers": (timeline([event("12/25 9:05"), event("12/24 23:50"), event("12/25 10:00"), event("12/25 0:10")]),
                ["12/25 10:00", "12/25 9:05", "12/25 0:10", "12/24 23:50"]),
    "iso": (timeline([event("2026-12-25T02:50:00Z"), event("2027-01-01T00:10:00Z"), event("2026-12-31T23:50:00Z")]),
            ["2027-01-01T00:10:00Z", "2026-12-31T23:50:00Z", "2026-12-25T02:50:00Z"]),
    "japanese": (timeline([event("12月25日 9時5分"), event("12月25日 10時0分"), event("12月24日 23時50分")]),
                 ["12月25日 10時0分", "12月25日 9時5分", "12月24日 23時50分"]),
    # Not written the same way: as written (and a warning, see WARNS).
    "mixed": (timeline([event("12/24 23:50"), event("0:10"), event("9:05")]), ["12/24 23:50", "0:10", "9:05"]),
    "no-time": (timeline([event("11:10"), event(None), event("12:40")]), ["11:10", "", "12:40"]),
    # Asked for the written order: no warning.
    "unsorted": (timeline([event("11:10"), event("10:52"), event("12:40")], " sort=false"), ["11:10", "10:52", "12:40"]),
    "unsorted-mixed": (timeline([event("12/24 23:50"), event("0:10")], ' sort="false"'), ["12/24 23:50", "0:10"]),
    "one": (timeline([event("10:00")]), ["10:00"]),
    "one-no-time": (timeline([event(None)]), [""]),
    "empty": (timeline([]), []),
}
# These warn, one warning each; no other case may.
WARNS = ("mixed", "no-time")

# Same time: (source, the texts in the order they must be shown).
TIES = {
    # Written oldest first: of the two at 11:10, the second one is the later.
    "tie-oldest-first": (timeline([event("10:52", body="A"), event("11:10", body="B"), event("11:10", body="C"), event("12:40", body="D")]), ["D", "C", "B", "A"]),
    # Written newest first: the first one is the later.
    "tie-newest-first": (timeline([event("12:40", body="D"), event("11:10", body="C"), event("11:10", body="B"), event("10:52", body="A")]), ["D", "C", "B", "A"]),
}

# Colors: (kind argument, status, the kind expected).
COLORS = [
    (None, "発生", "danger"), (None, "調査中", "warning"), (None, "対応中", "warning"), (None, "復旧", "tips"),
    (None, "完了", "tips"), (None, "予定", "info"), (None, "お知らせ", "info"),
    (None, "Resolved", "tips"), (None, "INVESTIGATING", "warning"), (None, "outage", "danger"), (None, "Scheduled", "info"),
    # A word that is not in the list, and no status at all.
    (None, "切り分け中", "plain"), (None, None, "plain"),
    # kind wins over the word, and gives a color to any word.
    ("warning", "切り分け中", "warning"), ("info", "復旧", "info"), ("danger", None, "danger"), ("TIPS", "発生", "tips"),
]

BODY = """Above the code, with **bold**.

```bash
squeue -u $USER
```

{{< info title="Note in the event" >}}
Inside the note.
{{< /info >}}

- one
- two
"""


def fixture(work, languages, broken=False):
    config = {
        "baseURL": "https://notey.test" + ("/docs/" if len(languages) > 1 else "/"),
        "title": "timeline",
        "theme": THEME.name,
        "themesDir": str(THEME.parent),
        "defaultContentLanguage": "ja",
        "defaultContentLanguageInSubdir": False,
        "languages": {lang: {"locale": "ja-JP" if lang == "ja" else "en-US"} for lang in languages},
        "disableKinds": ["taxonomy", "term", "RSS", "sitemap"],
        "markup": {"goldmark": {"renderer": {"unsafe": True}}},
        "params": {"fonts": {"google": False}},
    }
    (work / "hugo.json").write_text(json.dumps(config), encoding="utf-8")
    for lang in languages:
        suffix = "" if lang == "ja" else "." + lang
        mark = "" if lang == "ja" else " " + lang
        write(work, "_index%s.md" % suffix, {"title": "Home" + mark}, "Home.\n")
        write(work, "guides/_index%s.md" % suffix, {"title": "Guides" + mark})
        write(work, "guides/order%s.md" % suffix, {"title": "Order" + mark, "weight": 1},
              "".join(section(name, source) for name, (source, _) in ORDER.items()))
        write(work, "guides/ties%s.md" % suffix, {"title": "Ties" + mark, "weight": 2},
              "".join(section(name, source) for name, (source, _) in TIES.items()))
        write(work, "guides/colors%s.md" % suffix, {"title": "Colors" + mark, "weight": 3},
              timeline([event("10:%02d" % i, status, kind) for i, (kind, status, _) in enumerate(COLORS)], " open=true sort=false"))
        write(work, "guides/parts%s.md" % suffix, {"title": "Parts" + mark, "weight": 4},
              section("folded", timeline([event("10:52", "発生", body="Old."), event("11:10", "<b>& status</b>", body="Middle."), event("12:40 <i>", "復旧", body=BODY)]))
              + section("open", timeline([event("10:52", body="Old."), event("12:40", body="New.")], " open=true"))
              + section("alone", event("09:00", "予定", body="On its own."))
              + section("nested", "{{< columns >}}\n{{< column >}}\n" + timeline([event("10:52", body="Old."), event("12:40", body="New.")]) + "{{< /column >}}\n{{< column >}}\nBeside.\n{{< /column >}}\n{{< /columns >}}\n"))
        if broken:
            write(work, "guides/broken%s.md" % suffix, {"title": "Broken" + mark, "weight": 5}, timeline([event("10:00", "x", "green")]))


def hugo(work):
    return subprocess.run([HUGO, "--source", str(work), "--destination", str(work / "public")], capture_output=True, text=True)


def events(node):
    return node.find("div", "timeline-event")


def kind_of(item):
    kinds = [c[len("timeline-event--"):] for c in item.classes() if c.startswith("timeline-event--") and c != "timeline-event--latest"]
    assert len(kinds) == 1 and kinds[0] in KINDS, "kinds of an event: %r" % item.classes()
    return kinds[0]


def by_id(root, name):
    found = [n for n in root.walk() if n.attrs.get("id") == name]
    assert len(found) == 1, "block %s: found %d" % (name, len(found))
    return found[0]


def check_shape(label, block, count, lang, folded=True):
    """One timeline: the first event is the newest, the others are folded with their count."""
    line = block.one("div", "timeline")
    items = events(line)
    assert len(items) == count, "%s: %d events, expected %d" % (label, len(items), count)
    marked = ["timeline-event--latest" in i.classes() for i in items]
    assert marked == [True] + [False] * (count - 1) if count else marked == [], "%s: the newest event is marked %r" % (label, marked)
    if count:
        assert items[0].one("span", "timeline-latest").text() == WORDS[lang]["latest"], label + ": label of the newest event"
        assert items[0].parent is line, label + ": the newest event is folded away"
    assert len(line.find("span", "timeline-latest")) == min(count, 1), label + ": more than one newest event"
    details = line.find("details", "timeline-more")
    if count > 1 and folded:
        assert len(details) == 1 and "open" not in details[0].attrs, label + ": the earlier events are not folded"
        assert len(events(details[0])) == count - 1, label + ": the folded events"
        got = [s.text() for s in details[0].one("summary").find("span")]
        assert got == [WORDS[lang]["show"] % (count - 1), WORDS[lang]["hide"]], "%s: the button says %r" % (label, got)
    else:
        assert not details, label + ": a fold that is not wanted"
    return items


def check_site(name, languages):
    work = Path(tempfile.mkdtemp(prefix="notey-timeline-"))
    ok = False
    try:
        fixture(work, languages)
        done = hugo(work)
        out = done.stdout + done.stderr
        assert done.returncode == 0, name + ": hugo failed\n" + out
        # One warning for every timeline whose times cannot be compared, on every page that holds one, and no other.
        warned = [line for line in out.splitlines() if "WARN" in line]
        assert len(warned) == len(WARNS) * len(languages) and all("timeline: the times of the events are not written the same way" in w for w in warned), "%s: warnings\n%s" % (name, out)
        base = "/docs" if len(languages) > 1 else ""
        checks = 0
        for lang in languages:
            label = "%s [%s]" % (name, lang)
            public = work / "public" / (lang if lang != "ja" else "")
            assert base == "" or (work / "public").exists()

            # ---- Order
            root = page(public / "guides" / "order" / "index.html")
            for case, (_, want) in ORDER.items():
                items = check_shape("%s %s" % (label, case), by_id(root, case), len(want), lang)
                got = [i.one("div", "timeline-time").text() for i in items]
                assert got == want, "%s: %s is shown as %r, expected %r" % (label, case, got, want)
                checks += 1

            # ---- Same time
            root = page(public / "guides" / "ties" / "index.html")
            for case, (_, want) in TIES.items():
                items = check_shape("%s %s" % (label, case), by_id(root, case), len(want), lang)
                got = [i.one("div", "timeline-text").text() for i in items]
                assert got == want, "%s: %s is shown as %r, expected %r" % (label, case, got, want)
                checks += 1

            # ---- Colors
            root = page(public / "guides" / "colors" / "index.html")
            items = check_shape(label + " colors", root.one("article"), len(COLORS), lang, folded=False)
            for item, (kind, status, want) in zip(items, COLORS):
                assert kind_of(item) == want, "%s: kind=%r status=%r is %s, expected %s" % (label, kind, status, kind_of(item), want)
                tags = item.find("span", "timeline-status")
                assert [t.text() for t in tags] == ([status] if status else []), "%s: status %r is shown as %r" % (label, status, [t.text() for t in tags])
                checks += 1
            # Without a status and without being the newest, there is no empty row of labels.
            assert not items[12].find("p", "timeline-tags"), label + ": an empty row of labels"

            # ---- Parts
            root = page(public / "guides" / "parts" / "index.html")
            items = check_shape(label + " folded", by_id(root, "folded"), 3, lang)
            newest = items[0]
            # Time and status are text: no element comes out of them.
            assert newest.one("div", "timeline-time").text() == "12:40 <i>" and not newest.one("div", "timeline-time").children, label + ": the time is not text"
            assert items[1].one("span", "timeline-status").text() == "<b>& status</b>" and not items[1].one("span", "timeline-status").children, label + ": the status is not text"
            assert kind_of(items[1]) == "plain", label + ": a status that is no word of the list"
            text = newest.one("div", "timeline-text")
            assert text.one("strong").text() == "bold", label + ": Markdown in an event"
            assert "squeue -u $USER" in text.one("div", "code").text(), label + ": code in an event"
            assert text.one("aside", "note--info").text() == "Note in the event Inside the note.", label + ": a note box in an event"
            assert [li.text() for li in text.find("li")] == ["one", "two"], label + ": a list in an event"
            check_shape(label + " open", by_id(root, "open"), 2, lang, folded=False)
            # An event on its own: shown, not marked as the newest.
            alone = by_id(root, "alone").one("div", "timeline")
            item = alone.one("div", "timeline-event")
            assert "timeline-event--latest" not in item.classes() and not alone.find("span", "timeline-latest"), label + ": an event on its own is marked as the newest"
            assert kind_of(item) == "info" and item.one("div", "timeline-text").text() == "On its own.", label + ": an event on its own"
            # A timeline inside another shortcode.
            column = by_id(root, "nested").find("div", "column")[0]
            got = [i.one("div", "timeline-time").text() for i in check_shape(label + " nested", column, 2, lang)]
            assert got == ["12:40", "10:52"], "%s: nested timeline %r" % (label, got)
            # The folder's cards show the pages' summaries: the pages keep their own events, none twice.
            assert len(events(root.one("article"))) == 3 + 2 + 1 + 2, label + ": events on the page"
            checks += 4

        # ---- A kind that does not exist stops the build, and says where
        shutil.rmtree(work / "public")
        fixture(work, languages, broken=True)
        done = hugo(work)
        out = done.stdout + done.stderr
        assert done.returncode != 0 and "event: kind must be info, tips, warning or danger" in out and "broken" in out, name + ": a wrong kind\n" + out
        checks += 1
        ok = True
        return checks
    finally:
        if ok:
            shutil.rmtree(work)
        else:
            print("kept for inspection:", work)


def main():
    print(subprocess.check_output([HUGO, "version"], text=True).strip())
    for name, languages in (("Japanese-only root", ("ja",)), ("bilingual /docs/", ("ja", "en"))):
        print("PASS %s: %d checks of order, colors and folding" % (name, check_site(name, languages)))
    print("timeline: ok")


if __name__ == "__main__":
    main()
