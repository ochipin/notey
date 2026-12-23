#!/usr/bin/env python3
"""Check that relative Markdown links lead to the same place on every page.

A Markdown link such as [next](../other/) is relative to the page it was
written on. Printed as written, it only works on that page: when the same
content is shown somewhere else (a summary on the home page, a list page), the
browser resolves it from that other page and the link breaks. The theme
therefore resolves a relative destination from the page's own URL and prints
a path from the site root.

On the page itself the destination must not change. Paths that start with "/",
"#" or "?", URLs with a scheme, and destinations that cannot be read as a URL
are left as they were. button, card and menu entries keep their own rule: a
path without a leading "/" is a path from the site root.

Requires Python 3 and Hugo 0.173.0 or later. Set NOTEY_HUGO to select Hugo.
Uses only local files and Python's standard library; no browser or packages.
"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from html.parser import HTMLParser


THEME = Path(__file__).resolve().parent.parent
HUGO = os.environ.get("NOTEY_HUGO", "hugo")

# Everything above the summary divider is also shown on the home page.
ARTICLE = """
[up](../other/)
[down](sub/)
[anchor](../other/#sec)
[file](doc.pdf)
[encoded](my%20file.pdf)
[root](/news/other/)
[fragment](#detail)
[query](?q=1)
[external](https://example.org/a/)
[mail](mailto:someone@example.org)
[protocol](//example.org/b/)
[broken](100%.pdf)

{{< button href="news/other/" >}}button{{< /button >}}

<!--more-->

## detail

[below](../other/)
"""

# A page that is a single file, not a directory with index.md.
PLAIN = """
[sibling](../other/)
[child](extra/)
"""

NAMES = ("up", "down", "anchor", "file", "encoded", "root", "fragment", "query", "external",
         "mail", "protocol", "broken", "button", "below", "sibling", "child", "menu")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = {}
        self.href = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")

    def handle_data(self, data):
        if self.href is not None and data.strip() in NAMES:
            self.found.setdefault(data.strip(), self.href)

    def handle_endtag(self, tag):
        if tag == "a":
            self.href = None


def links(file):
    parser = Links()
    parser.feed(file.read_text(encoding="utf-8"))
    return parser.found


def write(work, file, title, body=""):
    path = work / "content" / file
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\ntitle: %s\n---\n%s" % (title, body), encoding="utf-8")


def build(name, site_prefix, languages):
    work = Path(tempfile.mkdtemp(prefix="notey-relative-"))
    ok = False
    try:
        config = {
            "baseURL": "https://notey.test" + site_prefix,
            "title": "relative",
            "theme": THEME.name,
            "themesDir": str(THEME.parent),
            "defaultContentLanguage": "ja",
            "defaultContentLanguageInSubdir": False,
            "languages": {lang: {"locale": "ja-JP" if lang == "ja" else "en-US"} for lang in languages},
            "disableKinds": ["taxonomy", "term", "RSS", "sitemap"],
            "params": {"fonts": {"google": False}},
            "menus": {"main": [{"name": "menu", "url": "news/", "weight": 1}]},
        }
        (work / "hugo.json").write_text(json.dumps(config), encoding="utf-8")
        # The theme has no page that shows another page's content yet, so the
        # fixture brings its own: the home page prints the article's summary.
        shortcodes = work / "layouts" / "_shortcodes"
        shortcodes.mkdir(parents=True)
        (shortcodes / "summary-of.html").write_text(
            '{{ with site.GetPage (.Get 0) }}<div class="summary-of">{{ .Summary }}</div>{{ end }}\n',
            encoding="utf-8")
        for lang in languages:
            suffix = "" if lang == "ja" else "." + lang
            write(work, "_index%s.md" % suffix, "home", '\n{{< summary-of "/news/renewal" >}}\n')
            write(work, "news/_index%s.md" % suffix, "news")
            write(work, "news/renewal/index%s.md" % suffix, "renewal", ARTICLE)
            write(work, "news/other%s.md" % suffix, "other", "\n## sec\n")
            write(work, "news/plain%s.md" % suffix, "plain", PLAIN)
        (work / "content" / "news" / "renewal" / "doc.pdf").write_bytes(b"%PDF-1.4\n")
        done = subprocess.run([HUGO, "--quiet", "--source", str(work), "--destination", str(work / "public")],
                              capture_output=True, text=True)
        assert done.returncode == 0, name + ": hugo failed\n" + done.stdout + done.stderr

        checks = 0
        for lang in languages:
            root = site_prefix.rstrip("/") + ("" if lang == "ja" else "/" + lang)
            # button and menu entries are not Markdown links and keep their own
            # rule: a path without a leading "/" is a path from the site root,
            # without a language prefix (relURL). This check only pins that the
            # rule is the same on every page and was not changed.
            site_root = site_prefix.rstrip("/")
            public = work / "public" / ("" if lang == "ja" else lang)
            above = {
                "up": root + "/news/other/",
                "down": root + "/news/renewal/sub/",
                "anchor": root + "/news/other/#sec",
                "file": root + "/news/renewal/doc.pdf",
                "encoded": root + "/news/renewal/my%20file.pdf",
                "root": root + "/news/other/",
                "fragment": "#detail",
                "query": "?q=1",
                "external": "https://example.org/a/",
                "mail": "mailto:someone@example.org",
                "protocol": "//example.org/b/",
                # Not a URL ("%" without two hex digits): left alone. Hugo's HTML
                # escaping writes the stray "%" as "%25", as it did before.
                "broken": "100%25.pdf",
                "button": site_root + "/news/other/",
            }
            pages = (
                # The page the links were written on: every link, as before for those that are not relative.
                ("article", public / "news" / "renewal" / "index.html",
                 dict(above, below=root + "/news/other/", menu=site_root + "/news/")),
                # The same links shown on another page lead to the same place.
                ("home", public / "index.html", dict(above, menu=site_root + "/news/")),
                ("plain", public / "news" / "plain" / "index.html",
                 {"sibling": root + "/news/other/", "child": root + "/news/plain/extra/"}),
            )
            for page, file, want in pages:
                found = links(file)
                for key, value in want.items():
                    assert found.get(key) == value, "%s (%s, %s): %s = %r, want %r" % (
                        name, lang, page, key, found.get(key), value)
                    checks += 1
            assert "below" not in links(public / "index.html"), name + ": the home page shows more than the summary"
        ok = True
        return checks
    finally:
        if ok:
            shutil.rmtree(work, ignore_errors=True)
        else:
            print("Failed fixture retained at %s" % work)


def main():
    print(subprocess.check_output([HUGO, "version"], text=True).strip())
    total = 0
    for site_prefix in ("/", "/docs/"):
        for languages in (("ja",), ("ja", "en")):
            name = "%s %s" % (site_prefix, "+".join(languages))
            checks = build(name, site_prefix, languages)
            print("PASS %s: %d links" % (name, checks))
            total += checks
    print("relative links: ok (%d links)" % total)


if __name__ == "__main__":
    main()
