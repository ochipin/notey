#!/usr/bin/env python3
"""Check the news pages: list, categories, article, sidebar and the news shortcode.

A folder whose _index.md asks for "layout: news" is a news folder. Its
subfolders are categories, its pages are articles. This check builds small
sites and reads the generated HTML:

  - the list is paged by Hugo (20 a page), newest first, under year headings,
    with a tab and a count for every category, and has no table of contents;
  - a category shows the same list for its own articles, without a setting;
  - the sidebar of a news folder lists the categories, not the articles, while
    other folders keep listing their pages;
  - an article shows "NEW" (hidden, for the browser to decide), its category
    and its date, the older and the newer article by date, and the way back;
  - the news shortcode shows the newest article with the text above
    <!--more-->, else its description, else its first paragraph;
  - dates read the same in every language (2026.12.09 Wed);
  - the wording does not call the articles "news": a news folder also holds
    notes, guides or release logs. Links to the list are named after the
    folder ("All in <folder title>", "Back to <folder title>"), with the title
    written as text, not as HTML;
  - params.news.newDays / newBy change what "NEW" counts from.

Requires Python 3 and Hugo 0.173.0 or later. Set NOTEY_HUGO to select Hugo.
Uses only local files and Python's standard library; no browser or packages.
Whether "NEW" is shown is decided in the browser (assets/js/40.news.js) and is
not covered here.
"""

import datetime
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
DATE = re.compile(r"^\d{4}\.\d{2}\.\d{2} (Mon|Tue|Wed|Thu|Fri|Sat|Sun)$")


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


def stamp(day):
    return day.isoformat() + "T10:00:00+09:00"


ABOVE = """Above the divider.

{{< card title="Card in the summary" >}}
{{< actions >}}
{{< button href="/guides/first/" >}}Go{{< /button >}}
{{< /actions >}}
{{< /card >}}

<!--more-->

Below the divider.

## Heading in the article

More.
"""


def fixture(work, languages, cascade, news_params):
    config = {
        "baseURL": "https://notey.test" + ("/docs/" if len(languages) > 1 else "/"),
        "title": "news",
        "theme": THEME.name,
        "themesDir": str(THEME.parent),
        "defaultContentLanguage": "ja",
        "defaultContentLanguageInSubdir": False,
        "languages": {lang: {"locale": "ja-JP" if lang == "ja" else "en-US"} for lang in languages},
        "disableKinds": ["taxonomy", "term", "RSS", "sitemap"],
        "params": {"fonts": {"google": False}},
    }
    if news_params is not None:
        config["params"]["news"] = news_params
    (work / "hugo.json").write_text(json.dumps(config), encoding="utf-8")

    last = datetime.date(2026, 12, 19)
    articles = {}  # language -> list of (date, url path below the language root, category or None)
    for lang in languages:
        suffix = "" if lang == "ja" else "." + lang
        mark = "" if lang == "ja" else " " + lang
        root = {"title": "News" + mark, "layout": "news", "description": "About the news."}
        if cascade:
            # Handing the layout down to the categories must not turn each of them into a news folder.
            root["cascade"] = [{"target": {"kind": "section"}, "layout": "news"}]
        write(work, "news/_index%s.md" % suffix, root)
        write(work, "news/alpha/_index%s.md" % suffix, {"title": "Alpha" + mark, "weight": 1})
        write(work, "news/beta/_index%s.md" % suffix, {"title": "Beta" + mark, "weight": 2})
        found = []
        # The newest article: a summary divider, in category alpha, as a page bundle.
        write(work, "news/alpha/newest/index%s.md" % suffix, {"title": "Newest" + mark, "date": stamp(last), "lastmod": stamp(last + datetime.timedelta(days=2))}, ABOVE)
        found.append((last, "news/alpha/newest/", "alpha"))
        # English has fewer articles: a list only holds what exists in its language.
        count = 23 if lang == "ja" else 4
        for i in range(count):
            day = last - datetime.timedelta(days=20 * (i + 1))
            category = "alpha" if i % 3 else "beta"
            write(work, "news/%s/old-%02d%s.md" % (category, i, suffix), {"title": "Old %02d%s" % (i, mark), "date": stamp(day)}, "Body %d.\n" % i)
            found.append((day, "news/%s/old-%02d/" % (category, i), category))
        day = last - datetime.timedelta(days=5)
        write(work, "news/direct%s.md" % suffix, {"title": "Direct" + mark, "date": stamp(day)}, "Directly in the news folder.\n")
        found.append((day, "news/direct/", None))
        articles[lang] = sorted(found, key=lambda a: a[0], reverse=True)

        # Two more news folders for the summary rules of the shortcode.
        write(work, "described/_index%s.md" % suffix, {"title": "Described" + mark, "layout": "news"})
        write(work, "described/one%s.md" % suffix, {"title": "With description" + mark, "date": stamp(last), "description": "The <description> text."}, "First paragraph.\n\nSecond paragraph.\n")
        write(work, "described/two%s.md" % suffix, {"title": "Second" + mark, "date": stamp(last - datetime.timedelta(days=1))}, "Body.\n")
        # A title with characters that mean something in HTML: the links named after the folder must print it as text.
        write(work, "plain/_index%s.md" % suffix, {"title": "Plain <b>& simple</b>" + mark, "layout": "news"})
        write(work, "plain/one%s.md" % suffix, {"title": "Without either" + mark, "date": stamp(last)}, "First paragraph.\n\nSecond paragraph.\n")

        write(work, "guides/_index%s.md" % suffix, {"title": "Guides" + mark})
        write(work, "guides/first%s.md" % suffix, {"title": "First guide" + mark, "weight": 1}, "\n## Section\n\nText.\n")
        write(work, "guides/second%s.md" % suffix, {"title": "Second guide" + mark, "weight": 2}, "Text.\n")
        # A page that asks for the folder layout by mistake is still a page.
        write(work, "guides/mistake%s.md" % suffix, {"title": "Mistake" + mark, "layout": "news", "weight": 3}, "Still a page.\n")
        write(work, "_index%s.md" % suffix, {"title": "Home" + mark},
              '\n{{< news >}}\n\n{{< news section="/described" count=1 title="Custom heading" >}}\n\n{{< news section="/plain" count=0 >}}\n\n{{< news section="/missing" >}}\n')
    return articles


def hrefs(nodes):
    return [n.attrs.get("href") for n in nodes]


# The wording around a news folder (i18n/*.yaml, "news"). It must fit any folder of dated articles, so it
# says "article" and names the folder by its title. Until 2026-12-25 it said "news" ("All news",
# "Back to the news list"), which read wrong on a folder of technical notes shown on a home page.
WORDS = {
    "ja": {
        "latest": "新着情報", "view_all": "「%s」の一覧", "recent": "これまでの記事", "view_past": "過去の記事をすべて見る",
        "newer": "新しい記事", "older": "過去の記事", "prev": "前の記事", "next": "次の記事", "back": "「%s」の一覧へ戻る",
        "categories": "カテゴリ", "pager": "ページ送り",
    },
    "en": {
        "latest": "What's new", "view_all": "See all in %s", "recent": "Earlier articles", "view_past": "See all earlier articles",
        "newer": "Newer", "older": "Older", "prev": "Previous article", "next": "Next article", "back": "Back to %s",
        "categories": "Categories", "pager": "Pages",
    },
}


def check_words(name, node):
    """Nothing that readers see or hear in a news block calls the articles "news"."""
    labels = [n.attrs.get("aria-label") or "" for n in node.walk()]
    for text in [node.text()] + labels:
        assert "お知らせ" not in text, "%s: the wording still says お知らせ: %r" % (name, text[:80])
    # The titles of the fixture say "News" ("News", "News en"), and those are not wording: in English, look at the labels only.
    for label in labels:
        assert "news" not in label.lower(), "%s: a label still says news: %r" % (name, label)


def check_list(name, public, root, items, total_alpha, total_beta, mark):
    """The list of the news folder: two pages of 20, newest first."""
    seen = []
    pages = (len(items) + 19) // 20
    for number in range(1, pages + 1):
        file = public / "news" / "index.html" if number == 1 else public / "news" / "page" / str(number) / "index.html"
        doc = page(file)
        article = doc.one("article", "news")
        assert not doc.find("aside", "toc-col"), name + ": a list page has a table of contents"
        assert article.one("h1").text() == "News" + mark, name + ": list title"

        words = WORDS["en" if mark else "ja"]
        assert article.one("nav", "news-tabs").attrs.get("aria-label") == words["categories"], name + ": label of the category tabs"
        check_words(name + " list", article)
        tabs = article.one("nav", "news-tabs").find("a", "news-tab")
        want_tabs = ["%s %d" % ("All" if mark else "すべて", len(items)), "Alpha%s %d" % (mark, total_alpha), "Beta%s %d" % (mark, total_beta)]
        assert [t.text() for t in tabs] == want_tabs, "%s: tabs %r, want %r" % (name, [t.text() for t in tabs], want_tabs)
        assert hrefs(tabs) == [root + "/news/", root + "/news/alpha/", root + "/news/beta/"], "%s: tab links %r" % (name, hrefs(tabs))
        assert [("aria-current" in t.attrs) for t in tabs] == [True, False, False], name + ": the tab of the whole list is the current one"

        rows = article.find("a", "news-row")
        want = items[(number - 1) * 20:number * 20]
        assert hrefs(rows) == [root + "/" + a[1] for a in want], "%s: page %d rows %r" % (name, number, hrefs(rows))
        for row, (day, _, category) in zip(rows, want):
            date = row.one("time", "news-date")
            assert DATE.match(date.text()), "%s: date %r is not written like 2026.12.09 Wed" % (name, date.text())
            assert date.text() == day.strftime("%Y.%m.%d %a"), "%s: date %r" % (name, date.text())
            labels = [c.text() for c in row.find("span", "news-cat")]
            assert labels == ([category.capitalize() + mark] if category else []), "%s: category label %r" % (name, labels)
        years = [h.text() for h in article.find("h2", "news-year")]
        want_years = []
        for day, _, _ in want:
            label = "%d年" % day.year if not mark else str(day.year)
            if not want_years or want_years[-1] != label:
                want_years.append(label)
        assert years == want_years, "%s: year headings %r, want %r" % (name, years, want_years)

        pager = article.find("nav", "news-pager")
        if pages > 1:
            links = pager[0].find("a")
            assert pager[0].attrs.get("aria-label") == words["pager"], name + ": label of the pager"
            steps = {a.attrs.get("rel"): a.text() for a in links if a.attrs.get("rel")}
            assert steps == {rel: words[key] for rel, key in (("prev", "newer"), ("next", "older")) if rel in steps}, "%s: pager wording %r" % (name, steps)
            rels = {a.attrs.get("rel"): a.attrs.get("href") for a in links if a.attrs.get("rel")}
            assert ("prev" in rels) == (number > 1) and ("next" in rels) == (number < pages), "%s: pager on page %d: %r" % (name, number, rels)
            if number < pages:
                assert rels["next"] == root + "/news/page/%d/" % (number + 1), name + ": next page"
            current = [a.text() for a in links if a.attrs.get("aria-current") == "page"]
            assert current == [str(number)], "%s: current page %r" % (name, current)
        else:
            assert not pager, name + ": a pager for a single page"
        seen += hrefs(rows)
    assert len(seen) == len(set(seen)) == len(items), name + ": every article is listed once"
    return pages


def check_site(name, languages, cascade=False, news_params=None):
    work = Path(tempfile.mkdtemp(prefix="notey-news-"))
    ok = False
    try:
        articles = fixture(work, languages, cascade, news_params)
        done = subprocess.run([HUGO, "--source", str(work), "--destination", str(work / "public")], capture_output=True, text=True)
        assert done.returncode == 0, name + ": hugo failed\n" + done.stdout + done.stderr
        assert 'no folder "/missing"' in done.stdout + done.stderr, name + ": a missing folder is not reported"
        base = "/docs" if len(languages) > 1 else ""
        days = 30 if news_params is None else news_params.get("newDays", 30)
        checks = 0
        for lang in languages:
            mark = "" if lang == "ja" else " " + lang
            root = base + ("" if lang == "ja" else "/" + lang)
            public = work / "public" / ("" if lang == "ja" else lang)
            items = articles[lang]
            alpha = [a for a in items if a[2] == "alpha"]
            beta = [a for a in items if a[2] == "beta"]

            checks += check_list(name + " " + lang, public, root, items, len(alpha), len(beta), mark)

            # A category: the same list for its own articles, with no setting of its own.
            doc = page(public / "news" / "beta" / "index.html")
            article = doc.one("article", "news")
            assert not doc.find("aside", "toc-col"), name + ": a category page has a table of contents"
            assert article.one("h1").text() == "Beta" + mark, name + ": category title"
            assert hrefs(article.find("a", "news-row")) == [root + "/" + a[1] for a in beta][:20], name + ": category rows"
            tabs = article.one("nav", "news-tabs").find("a", "news-tab")
            assert [("aria-current" in t.attrs) for t in tabs] == [False, False, True], name + ": the tab of the category is the current one"
            assert tabs[0].text().endswith(" %d" % len(items)), name + ": the first tab counts every article, also on a category page"

            # Sidebar of the news folder: categories, each with its count, and no article.
            for file in (public / "news" / "index.html", public / "news" / "alpha" / "newest" / "index.html"):
                side = page(file).one("aside", "sidebar").find("a", "tree-link")
                assert hrefs(side) == [root + "/news/alpha/", root + "/news/beta/"], "%s: sidebar %r" % (name, hrefs(side))
                assert [a.text() for a in side] == ["Alpha%s %d" % (mark, len(alpha)), "Beta%s %d" % (mark, len(beta))], "%s: sidebar labels %r" % (name, [a.text() for a in side])
            marked = [a.attrs.get("aria-current") for a in page(public / "news" / "alpha" / "newest" / "index.html").one("aside", "sidebar").find("a", "tree-link")]
            assert marked == ["true", None], "%s: the category of the article is marked in the sidebar: %r" % (name, marked)
            # Other folders keep their pages in the sidebar, and their own list and pager.
            guide = page(public / "guides" / "first" / "index.html")
            side = hrefs(guide.one("aside", "sidebar").find("a", "tree-link"))
            assert side == [root + "/guides/first/", root + "/guides/second/", root + "/guides/mistake/"], "%s: guides sidebar %r" % (name, side)
            assert guide.find("aside", "toc-col"), name + ": an ordinary page lost its table of contents"
            assert not guide.find(None, "news-meta"), name + ": an ordinary page got the news line"
            assert page(public / "guides" / "index.html").find("div", "cards"), name + ": an ordinary folder lost its cards"
            mistake = page(public / "guides" / "mistake" / "index.html").one("article", "doc")
            assert "news" not in mistake.classes() and "Still a page." in mistake.text(), name + ": a page asking for the news layout"

            # The newest article.
            doc = page(public / "news" / "alpha" / "newest" / "index.html")
            article = doc.one("article", "news-article")
            meta = article.one("p", "news-meta")
            new = meta.find("span", "news-new")
            if days:
                since = items[0][0] if (news_params or {}).get("newBy") != "lastmod" else items[0][0] + datetime.timedelta(days=2)
                assert len(new) == 1 and "hidden" in new[0].attrs, name + ": NEW must be written hidden"
                assert new[0].attrs.get("data-news-new") == stamp(since), "%s: NEW counts from %r" % (name, new[0].attrs.get("data-news-new"))
                assert new[0].attrs.get("data-news-days") == str(days), name + ": NEW days"
            else:
                assert not new and not page(public / "news" / "index.html").find(None, "news-new"), name + ": newDays 0 still writes NEW"
            category = meta.one("a", "news-cat")
            assert category.attrs.get("href") == root + "/news/alpha/" and category.text() == "Alpha" + mark, name + ": category of the article"
            assert meta.one("time", "news-date").text() == items[0][0].strftime("%Y.%m.%d %a"), name + ": article date"
            assert doc.find("aside", "toc-col"), name + ": an article with headings keeps its table of contents"
            # The text of the article itself (a card inside it has a "prose" body of its own).
            text = [n for n in article.children if n.tag == "div" and "prose" in n.classes()][0].text()
            assert "Above the divider." in text and "Below the divider." in text, name + ": the article shows its whole text"
            cards = article.find("a", "pager-card")
            assert hrefs(cards) == [root + "/" + items[1][1]], "%s: the newest article links to the one before it only: %r" % (name, hrefs(cards))
            assert cards[0].attrs.get("rel") == "prev" and items[1][0].strftime("%Y.%m.%d") in cards[0].text(), name + ": older article"
            words = WORDS["en" if mark else "ja"]
            assert cards[0].one("span", "pager-dir").text().startswith(words["prev"] + " "), "%s: older article wording %r" % (name, cards[0].one("span", "pager-dir").text())
            assert article.one("p", "news-back").one("a").attrs.get("href") == root + "/news/", name + ": back to the list"
            assert article.one("p", "news-back").text() == words["back"] % ("News" + mark), "%s: back wording %r" % (name, article.one("p", "news-back").text())
            check_words(name + " article", article)
            # An article in the middle: older and newer by date, across categories.
            middle = page(public / Path(items[1][1]) / "index.html").one("article", "news-article")
            assert hrefs(middle.find("a", "pager-card")) == [root + "/" + items[2][1], root + "/" + items[0][1]], name + ": older and newer of the second article"
            dirs = [c.one("span", "pager-dir").text() for c in middle.find("a", "pager-card")]
            assert dirs[0].startswith(words["prev"] + " ") and dirs[1].startswith(words["next"] + " "), "%s: older and newer wording %r" % (name, dirs)
            assert not middle.one("p", "news-meta").find(None, "news-cat"), name + ": an article outside the categories has no category"
            last = page(public / Path(items[-1][1]) / "index.html").one("article", "news-article")
            assert hrefs(last.find("a", "pager-card")) == [root + "/" + items[-2][1]], name + ": the oldest article links to the newer one only"

            # The shortcode on the home page: three news folders, three ways to a summary.
            home = page(public / "index.html")
            blocks = home.find("section", "news-latest")
            assert len(blocks) == 3, "%s: %d news blocks on the home page (the missing folder prints nothing)" % (name, len(blocks))
            first, described, plain = blocks
            assert first.one("h3", "news-feature-title").one("a").attrs.get("href") == root + "/" + items[0][1], name + ": the large one is the newest article"
            body = first.one("div", "news-feature-body")
            assert "news-feature-body--auto" not in body.classes(), name + ": text above the divider is not cut"
            assert "Above the divider." in body.text() and "Below the divider." not in body.text(), name + ": summary is the text above the divider"
            assert body.one("article", "card").one("a", "btn").attrs.get("href") == root + "/guides/first/", name + ": parts in the summary are drawn"
            assert hrefs(first.find("a", "news-recent-item")) == [root + "/" + a[1] for a in items[1:4]], name + ": three articles beside it"
            for link in (first.one("a", "news-latest-all"), first.one("a", "news-recent-all")):
                assert link.attrs.get("href") == root + "/news/", name + ": link to the list"
            assert first.one("h2", "news-latest-title").text() == words["latest"], "%s: heading of the block %r" % (name, first.one("h2", "news-latest-title").text())
            assert first.one("a", "news-latest-all").text() == words["view_all"] % ("News" + mark), "%s: link to the list is named after the folder: %r" % (name, first.one("a", "news-latest-all").text())
            assert first.one("p", "news-recent-title").text() == words["recent"], "%s: heading of the earlier articles %r" % (name, first.one("p", "news-recent-title").text())
            assert first.one("a", "news-recent-all").text() == words["view_past"], "%s: link below the earlier articles %r" % (name, first.one("a", "news-recent-all").text())
            for block in blocks:
                check_words(name + " shortcode", block)
            # Each block names its own folder; a title is written as text, whatever characters it has.
            assert described.one("a", "news-latest-all").text() == words["view_all"] % ("Described" + mark), name + ": the second block names its own folder"
            named = plain.one("a", "news-latest-all")
            assert named.text() == words["view_all"] % ("Plain <b>& simple</b>" + mark) and not named.find("b"), "%s: a folder title with HTML characters: %r" % (name, named.text())
            back = page(public / "plain" / "one" / "index.html").one("p", "news-back").one("a")
            assert back.text() == words["back"] % ("Plain <b>& simple</b>" + mark) and not back.find("b"), "%s: back link of a folder title with HTML characters: %r" % (name, back.text())
            assert first.one("a", "news-feature-more").attrs.get("href") == root + "/" + items[0][1], name + ": read more"
            assert described.one("h2", "news-latest-title").text() == "Custom heading", name + ": title of the block"
            body = described.one("div", "news-feature-body")
            assert body.text() == "The <description> text." and "news-feature-body--auto" not in body.classes(), "%s: summary from the description: %r" % (name, body.text())
            assert len(described.find("a", "news-recent-item")) == 1, name + ": count=1"
            body = plain.one("div", "news-feature-body")
            assert body.text() == "First paragraph." and "news-feature-body--auto" in body.classes(), "%s: summary from the first paragraph: %r" % (name, body.text())
            assert "news-latest--single" in plain.classes() and not plain.find(None, "news-recent"), name + ": count=0"
        ok = True
        return checks
    finally:
        if ok:
            shutil.rmtree(work, ignore_errors=True)
        else:
            print("Failed fixture retained at %s" % work)


def check_sample():
    """The sample site must not write the summary divider inside its text.

    Hugo takes the first <!--more--> of a file for the divider wherever it
    stands, inside inline code too: a sample article that only mentioned the
    divider was cut there, and its page showed stray backticks (2026-12-22).
    The first one in a file has to be the divider itself, on a line of its own.
    """
    files = 0
    for file in sorted((THEME / "exampleSite" / "content").rglob("*.md")):
        lines = file.read_text(encoding="utf-8").splitlines()
        first = next((line for line in lines if "<!--more-->" in line), None)
        if first is None:
            continue
        files += 1
        assert first.strip() == "<!--more-->", "%s: the first <!--more--> is inside the text and cuts the article there: %r" % (
            file.relative_to(THEME), first.strip()[:80])
    return files


def main():
    print(subprocess.check_output([HUGO, "version"], text=True).strip())
    print("PASS sample site: the summary divider stands on its own line (%d files)" % check_sample())
    for name, args in (
        ("Japanese-only root", dict(languages=("ja",))),
        ("bilingual /docs/, layout handed down", dict(languages=("ja", "en"), cascade=True)),
        ("NEW off", dict(languages=("ja",), news_params={"newDays": 0})),
        ("NEW from lastmod for 7 days", dict(languages=("ja",), news_params={"newDays": 7, "newBy": "lastmod"})),
    ):
        pages = check_site(name, **args)
        print("PASS %s: lists (%d pages), categories, sidebar, articles and shortcode" % (name, pages))
    print("news: ok")


if __name__ == "__main__":
    main()
