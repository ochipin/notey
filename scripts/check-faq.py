#!/usr/bin/env python3
"""Check the FAQ pages: the list of questions, the kinds, a question's page and the sidebar.

A folder whose _index.md asks for "layout: faq" is an FAQ folder. Its
subfolders are kinds of questions, its pages are questions: the title is the
question, the text above <!--more--> the short answer shown in the list. This
check builds small sites and reads the generated HTML:

  - the list shows every question on one page, in the order of the sidebar
    (weight), not by date: the questions placed directly in the folder first,
    then one block per kind, with a link and a count for every kind at the top,
    and has no table of contents;
  - the short answer is the text above <!--more--> with its shortcodes, else
    the description, else the first paragraph;
  - "Read more" is shown only for a question whose page has more to say;
  - a kind shows its own questions, without a setting, and the way back;
  - the sidebar of an FAQ folder lists the kinds, not the questions, while
    other folders keep listing their pages;
  - a question's page is an ordinary page with the way back to the list, named
    after the folder, with the title written as text, not as HTML;
  - a page that asks for the faq layout by mistake is still a page.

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
    "ja": {"more": "詳しく見る", "kinds": "質問の種類", "back": "「%s」の一覧へ戻る"},
    "en": {"more": "Read more", "kinds": "Kinds of questions", "back": "Back to %s"},
}
# The title of the folder holds characters that mean something in HTML: it must come out as text.
TITLE = "FAQ <b>& more</b>"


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
    tree = Tree()
    tree.feed(raw)
    return tree.root


def write(work, file, front, body=""):
    path = work / "content" / file
    path.parent.mkdir(parents=True, exist_ok=True)
    # Front matter as JSON: Hugo reads it, and no value needs quoting by hand.
    path.write_text(json.dumps(front, ensure_ascii=False) + "\n" + body, encoding="utf-8")


def hrefs(nodes):
    return [n.attrs.get("href") for n in nodes]


# The questions of the fixture, in the order they must appear:
# (kind or None, file name, weight, body, description, short answer expected, more expected)
QUESTIONS = [
    # Placed directly in the FAQ folder: listed first, without a heading.
    (None, "direct", 1, "One paragraph only.\n", None, "One paragraph only.", False),
    # Kind "alpha" (weight 1). The files are named against the order of their weights.
    ("alpha", "zz-divider", 1,
     "Above the divider.\n\n> [!NOTE] Note in the answer\n> Inside the note.\n\n<!--more-->\n\nBelow the divider.\n\n## Heading on the page\n\nMore.\n",
     "Not used: the divider wins.", "Above the divider. Note in the answer Inside the note.", True),
    ("alpha", "mm-divider-last", 2, "Everything is above the divider.\n\n<!--more-->\n", None, "Everything is above the divider.", False),
    ("alpha", "aa-description", 3, "## Details\n\nThe body is only on the page.\n", "The description is the answer.", "The description is the answer.", True),
    # Kind "beta" (weight 2).
    ("beta", "description-only", 1, "", "A description and no body.", "A description and no body.", False),
    ("beta", "two-paragraphs", 2, "The first paragraph is the answer.\n\nThe second one is only on the page.\n", None, "The first paragraph is the answer.", True),
    # Below a subfolder of a kind: still a question of that kind.
    ("beta", "deep/nested", 3, "Nested, one paragraph.\n", None, "Nested, one paragraph.", False),
]


def fixture(work, languages):
    config = {
        "baseURL": "https://notey.test" + ("/docs/" if len(languages) > 1 else "/"),
        "title": "faq",
        "theme": THEME.name,
        "themesDir": str(THEME.parent),
        "defaultContentLanguage": "ja",
        "defaultContentLanguageInSubdir": False,
        "languages": {lang: {"locale": "ja-JP" if lang == "ja" else "en-US"} for lang in languages},
        "disableKinds": ["taxonomy", "term", "RSS", "sitemap"],
        "params": {"fonts": {"google": False}},
    }
    (work / "hugo.json").write_text(json.dumps(config), encoding="utf-8")
    for lang in languages:
        suffix = "" if lang == "ja" else "." + lang
        mark = "" if lang == "ja" else " " + lang
        write(work, "_index%s.md" % suffix, {"title": "Home" + mark}, "Home.\n")
        write(work, "faq/_index%s.md" % suffix, {"title": TITLE + mark, "layout": "faq", "description": "About the questions."})
        write(work, "faq/alpha/_index%s.md" % suffix, {"title": "Alpha" + mark, "weight": 1})
        write(work, "faq/beta/_index%s.md" % suffix, {"title": "Beta" + mark, "weight": 2})
        write(work, "faq/beta/deep/_index%s.md" % suffix, {"title": "Deep" + mark, "weight": 9})
        # A kind without a question: no button, no block.
        write(work, "faq/empty/_index%s.md" % suffix, {"title": "Empty" + mark, "weight": 3})
        for kind, name, weight, body, description, _, _ in QUESTIONS:
            front = {"title": "Question %s%s" % (name, mark), "weight": weight}
            if description:
                front["description"] = description
            write(work, "faq/%s%s%s.md" % (kind + "/" if kind else "", name, suffix), front, body)
        # Other folders are not touched.
        write(work, "guides/_index%s.md" % suffix, {"title": "Guides" + mark})
        write(work, "guides/first%s.md" % suffix, {"title": "First" + mark, "weight": 1}, "## Heading\n\nText.\n")
        write(work, "guides/mistake%s.md" % suffix, {"title": "Mistake" + mark, "weight": 2, "layout": "faq"}, "Still a page.\n")


def check_item(name, item, root, lang, mark, question):
    kind, file, _, _, _, answer, more = question
    url = "%s/faq/%s%s/" % (root, kind + "/" if kind else "", file)
    want_id = ((kind + "-") if kind else "") + file.replace("/", "-")
    assert item.attrs.get("id") == want_id, "%s: id of %s is %r" % (name, file, item.attrs.get("id"))
    assert item.one("span", "faq-q-text").text() == "Question %s%s" % (file, mark), "%s: question of %s" % (name, file)
    got = item.one("div", "faq-a").text()
    assert got == answer, "%s: answer of %s is %r" % (name, file, got)
    links = item.find("p", "faq-more")
    assert bool(links) == more, "%s: %s %s a link to its page" % (name, file, "lacks" if more else "has")
    if more:
        link = links[0].one("a")
        assert link.attrs.get("href") == url and link.text() == WORDS[lang]["more"], "%s: link of %s: %r %r" % (name, file, link.attrs.get("href"), link.text())
    # What is below the divider, or beyond the answer, stays on the page.
    for hidden in ("Below the divider.", "Heading on the page", "The body is only on the page.", "The second one is only on the page.", "Not used"):
        assert hidden not in item.text(), "%s: %s shows %r in the list" % (name, file, hidden)


def check_site(name, languages):
    work = Path(tempfile.mkdtemp(prefix="notey-faq-"))
    ok = False
    try:
        fixture(work, languages)
        done = subprocess.run([HUGO, "--source", str(work), "--destination", str(work / "public")], capture_output=True, text=True)
        assert done.returncode == 0, name + ": hugo failed\n" + done.stdout + done.stderr
        assert "WARN" not in done.stdout + done.stderr, name + ": hugo warns\n" + done.stdout + done.stderr
        base = "/docs" if len(languages) > 1 else ""
        checks = 0
        for lang in languages:
            mark = "" if lang == "ja" else " " + lang
            root = base + ("" if lang == "ja" else "/" + lang)
            public = work / "public" / ("" if lang == "ja" else lang)
            words = WORDS[lang]
            title = TITLE + mark
            label = name + " " + lang

            # ---- The list of the FAQ folder
            file = public / "faq" / "index.html"
            raw = file.read_text(encoding="utf-8")
            doc = page(file)
            article = doc.one("article", "faq")
            assert not doc.find("aside", "toc-col"), label + ": the list has a table of contents"
            assert article.one("h1").text() == title and "<b>&amp; more</b>" not in raw, label + ": the title of the folder is not written as text"
            nav = article.one("nav", "faq-kinds")
            assert nav.attrs.get("aria-label") == words["kinds"], label + ": label of the kinds"
            kinds = nav.find("a", "faq-kind")
            assert hrefs(kinds) == ["#alpha", "#beta"], "%s: kinds %r" % (label, hrefs(kinds))
            assert [k.text() for k in kinds] == ["Alpha%s 3" % mark, "Beta%s 3" % mark], "%s: kinds read %r" % (label, [k.text() for k in kinds])
            groups = article.find("section", "faq-group")
            assert [g.attrs.get("id") for g in groups] == [None, "alpha", "beta"], "%s: blocks %r" % (label, [g.attrs.get("id") for g in groups])
            assert not groups[0].find("h2"), label + ": the questions of the folder itself have a heading"
            heads = [g.one("h2", "faq-kind-title") for g in groups[1:]]
            assert [h.text() for h in heads] == ["Alpha" + mark, "Beta" + mark], label + ": headings of the kinds"
            assert hrefs([h.one("a") for h in heads]) == [root + "/faq/alpha/", root + "/faq/beta/"], label + ": headings link to the kinds"
            items = article.find("li", "faq-item")
            assert len(items) == len(QUESTIONS), "%s: %d questions in the list" % (label, len(items))
            for item, question in zip(items, QUESTIONS):
                check_item(label, item, root, lang, mark, question)
                checks += 1
            ids = [n.attrs["id"] for n in doc.walk() if "id" in n.attrs]
            assert len(ids) == len(set(ids)), "%s: an id is used twice: %r" % (label, sorted(i for i in ids if ids.count(i) > 1))
            # The answer above the divider keeps its note box (written as an alert; until 2026-12 as the `info` shortcode).
            assert items[1].find("aside", "note--info"), label + ": the note box above the divider is not rendered"
            assert not article.find("p", "faq-back"), label + ": the list of the folder links back to itself"

            # ---- A kind: its own questions (nested ones included), no setting of its own, and the way back
            file = public / "faq" / "beta" / "index.html"
            raw = file.read_text(encoding="utf-8")
            doc = page(file)
            article = doc.one("article", "faq")
            assert not doc.find("aside", "toc-col"), label + ": a kind has a table of contents"
            assert article.one("h1").text() == "Beta" + mark, label + ": title of the kind"
            assert not article.find("nav", "faq-kinds") and not article.find("h2", "faq-kind-title"), label + ": a kind repeats the kinds"
            own = [q for q in QUESTIONS if q[0] == "beta"]
            items = article.find("li", "faq-item")
            assert len(items) == len(own), "%s: %d questions in the kind" % (label, len(items))
            for item, question in zip(items, own):
                check_item(label + " (kind)", item, root, lang, mark, question)
            back = article.one("p", "faq-back").one("a")
            assert back.attrs.get("href") == root + "/faq/" and back.text() == words["back"] % title, "%s: way back from a kind: %r" % (label, back.text())
            assert "<b>&amp; more</b>" not in raw and "<b>& more</b>" not in raw, label + ": the title of the folder is written as HTML in the way back"
            # A folder below a kind lists the questions below it the same way.
            deep = page(public / "faq" / "beta" / "deep" / "index.html").one("article", "faq")
            assert len(deep.find("li", "faq-item")) == 1, label + ": a folder below a kind"

            # ---- A question's page: an ordinary page, with everything, and the way back
            file = public / "faq" / "alpha" / "zz-divider" / "index.html"
            raw = file.read_text(encoding="utf-8")
            doc = page(file)
            article = doc.one("article", "doc")
            assert "faq" not in article.classes(), label + ": a question's page is shown as a list"
            assert doc.find("aside", "toc-col"), label + ": a question's page lost its table of contents"
            text = article.text()
            assert "Above the divider." in text and "Below the divider." in text and "Heading on the page" in text, label + ": a question's page lost a part"
            back = article.one("p", "faq-back").one("a")
            assert back.attrs.get("href") == root + "/faq/" and back.text() == words["back"] % title, "%s: way back from a question: %r" % (label, back.text())
            assert "<b>&amp; more</b>" not in raw and "<b>& more</b>" not in raw, label + ": the title of the folder is written as HTML on a question's page"

            # ---- Sidebar of the FAQ folder: the kinds, each with its count, and no question
            for file in (public / "faq" / "index.html", public / "faq" / "alpha" / "zz-divider" / "index.html", public / "faq" / "beta" / "index.html"):
                side = page(file).one("aside", "sidebar").find("a", "tree-link")
                assert hrefs(side) == [root + "/faq/alpha/", root + "/faq/beta/", root + "/faq/empty/"], "%s: sidebar %r" % (label, hrefs(side))
                assert [a.text() for a in side] == ["Alpha%s 3" % mark, "Beta%s 3" % mark, "Empty%s 0" % mark], "%s: sidebar labels %r" % (label, [a.text() for a in side])
            marked = [a.attrs.get("aria-current") for a in page(public / "faq" / "alpha" / "zz-divider" / "index.html").one("aside", "sidebar").find("a", "tree-link")]
            assert marked == ["true", None, None], "%s: the kind of the question is marked in the sidebar: %r" % (label, marked)

            # ---- Other folders keep their pages in the sidebar, their cards and their table of contents
            guide = page(public / "guides" / "first" / "index.html")
            side = hrefs(guide.one("aside", "sidebar").find("a", "tree-link"))
            assert side == [root + "/guides/first/", root + "/guides/mistake/"], "%s: guides sidebar %r" % (label, side)
            assert guide.find("aside", "toc-col"), label + ": an ordinary page lost its table of contents"
            assert not guide.find("p", "faq-back"), label + ": an ordinary page got the way back to the FAQ"
            assert page(public / "guides" / "index.html").find("div", "cards"), label + ": an ordinary folder lost its cards"
            mistake = page(public / "guides" / "mistake" / "index.html").one("article", "doc")
            assert "faq" not in mistake.classes() and "Still a page." in mistake.text(), label + ": a page asking for the faq layout"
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
        print("PASS %s: list (%d questions), kinds, question pages and sidebar" % (name, check_site(name, languages)))
    print("faq: ok")


if __name__ == "__main__":
    main()
