#!/usr/bin/env python3
"""Check links to large files kept outside the site (params.storage).

Authored paths start with params.storage.prefix and carry no host name. With
params.storage.base (or HUGO_PARAMS_STORAGE_BASE) the base is put in front;
with an empty base the path stays under the site's baseURL.

Requires Python 3 and Hugo 0.166.0 or later. Set NOTEY_HUGO to select Hugo.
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

BODY = """
[data](/storage/public/sim/data.bin)

[spaces](/storage/public/my%20file%20%281%29.bin)

![picture](/storage/public/img/overview.png)

[page](/guide/)

[static](/files/manual.pdf)

[similar](/storagex/other.bin)

[external](https://example.org/storage/x.bin)

{{< video src="/storage/private/movie.mp4" >}}
"""


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = {}
        self.text = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "href" in attrs:
            self.text = attrs["href"]
        if tag == "img" and attrs.get("alt") == "picture":
            self.found["picture"] = attrs.get("src")
        if tag == "video":
            self.found["video"] = attrs.get("src")

    def handle_data(self, data):
        if self.text is not None and data.strip() in ("data", "spaces", "page", "static", "similar", "external"):
            self.found[data.strip()] = self.text

    def handle_endtag(self, tag):
        if tag == "a":
            self.text = None


def build(name, site_prefix, storage, env=None):
    work = Path(tempfile.mkdtemp(prefix="notey-storage-"))
    try:
        config = {
            "baseURL": "https://notey.test" + site_prefix,
            "title": "storage",
            "theme": THEME.name,
            "themesDir": str(THEME.parent),
            "defaultContentLanguage": "ja",
            "disableKinds": ["taxonomy", "term", "RSS", "sitemap"],
            "markup": {"goldmark": {"renderer": {"unsafe": True}}},
            "params": {"fonts": {"google": False}},
        }
        if storage is not None:
            config["params"]["storage"] = storage
        (work / "content" / "guide").mkdir(parents=True)
        (work / "hugo.json").write_text(json.dumps(config), encoding="utf-8")
        (work / "content" / "_index.md").write_text("---\ntitle: home\n---\n", encoding="utf-8")
        (work / "content" / "guide" / "_index.md").write_text("---\ntitle: guide\n---\n", encoding="utf-8")
        (work / "content" / "guide" / "files.md").write_text("---\ntitle: files\n---\n" + BODY, encoding="utf-8")
        run_env = dict(os.environ)
        run_env.pop("HUGO_PARAMS_STORAGE_BASE", None)
        run_env.update(env or {})
        done = subprocess.run([HUGO, "--quiet", "--source", str(work), "--destination", str(work / "public")],
                              env=run_env, capture_output=True, text=True)
        assert done.returncode == 0, name + ": hugo failed\n" + done.stdout + done.stderr
        parser = Links()
        parser.feed((work / "public" / "guide" / "files" / "index.html").read_text(encoding="utf-8"))
        return parser.found
    finally:
        shutil.rmtree(work, ignore_errors=True)


def expect(name, found, want):
    for key, value in want.items():
        assert found.get(key) == value, "%s: %s = %r, want %r" % (name, key, found.get(key), value)


def main():
    files = "https://files.example.com"

    # No base: the files live next to the site, under its baseURL.
    for site_prefix in ("/", "/docs/"):
        root = site_prefix.rstrip("/")
        found = build("no base " + site_prefix, site_prefix, None)
        expect("no base " + site_prefix, found, {
            "data": root + "/storage/public/sim/data.bin",
            "spaces": root + "/storage/public/my%20file%20%281%29.bin",
            "picture": root + "/storage/public/img/overview.png",
            "video": root + "/storage/private/movie.mp4",
            "page": root + "/guide/",
            "static": root + "/files/manual.pdf",
        })

    # A base from the site configuration: only paths under the prefix move to the other origin.
    for site_prefix in ("/", "/docs/"):
        root = site_prefix.rstrip("/")
        found = build("base " + site_prefix, site_prefix, {"base": files + "/"})
        expect("base " + site_prefix, found, {
            "data": files + "/storage/public/sim/data.bin",
            "spaces": files + "/storage/public/my%20file%20%281%29.bin",
            "picture": files + "/storage/public/img/overview.png",
            "video": files + "/storage/private/movie.mp4",
            "page": root + "/guide/",
            "static": root + "/files/manual.pdf",
            "similar": root + "/storagex/other.bin",
            "external": "https://example.org/storage/x.bin",
        })

    # The base usually comes from the environment, so the same content serves every environment.
    found = build("env", "/", None, {"HUGO_PARAMS_STORAGE_BASE": "http://fbq.example.com"})
    expect("env", found, {
        "data": "http://fbq.example.com/storage/public/sim/data.bin",
        "picture": "http://fbq.example.com/storage/public/img/overview.png",
        "static": "/files/manual.pdf",
    })

    # Another prefix: the default one is then an ordinary site path.
    found = build("prefix", "/", {"prefix": "/big/", "base": files})
    expect("prefix", found, {
        "data": "/storage/public/sim/data.bin",
        "static": "/files/manual.pdf",
    })
    found = build("prefix env", "/", {"prefix": "/files"}, {"HUGO_PARAMS_STORAGE_BASE": files})
    expect("prefix env", found, {
        "static": files + "/files/manual.pdf",
        "data": "/storage/public/sim/data.bin",
    })

    print("storage links: ok")


if __name__ == "__main__":
    main()
