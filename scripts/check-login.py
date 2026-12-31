#!/usr/bin/env python3
"""Check the "Login" / "Logout" links and the per-role search index.

A site that does not use Hugo roles must be built exactly as before: no link,
no extra attribute, no script, and the search index under /search/. A site
with a login-only edition (roles + params.showLogin) gets "Login" on the
public edition and "Logout" on the full edition, and nothing of a login-only
page may be written outside the full edition's directory.

Also fails on "ZgotmplZ" anywhere in the output. Hugo prints it in place of a
value it refuses to write; the search dialog once carried it on every page of
sites without params.showLogin.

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

SECRET_TITLE = "Only for members"
SECRET_BODY = "members-only-body-text"
LOCK = "sites:\n  matrix:\n    roles:\n      - \"! guest\"\n"
ROLES = {
    "roles": {"member": {"weight": 1}, "guest": {"weight": 2}},
    "defaultContentRole": "guest",
    "module": {"mounts": [{"source": "content", "target": "content", "sites": {"matrix": {"roles": ["**"]}}}]},
}
LINK = re.compile(r'<a class="hdr-login"([^>]*)>([^<]*)')
TRACES = ("hdr-login", "hdr-tools--login", "data-login", "data-logout", "data-search-login", "notey-login")


class Site:
    def __init__(self, name, root):
        self.name = name
        self.root = root

    def read(self, rel):
        path = self.root / rel
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    def files(self):
        return [p for p in self.root.rglob("*") if p.is_file()]

    def link(self, rel):
        """(attributes, text) of the header link of a page, or None."""
        found = LINK.search(self.read(rel))
        return (found.group(1), found.group(2).strip()) if found else None

    def check_clean(self):
        for path in self.files():
            if path.suffix in (".html", ".json", ".xml", ".js", ".css"):
                text = path.read_text(encoding="utf-8", errors="replace")
                assert "ZgotmplZ" not in text, "%s: ZgotmplZ in %s" % (self.name, path.relative_to(self.root))

    def outside(self, directory):
        """Files outside a directory that carry the login-only page's title or text."""
        hits = []
        for path in self.files():
            rel = path.relative_to(self.root).as_posix()
            if rel.startswith(directory + "/") or path.suffix not in (".html", ".json", ".xml"):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if SECRET_TITLE in text or SECRET_BODY in text:
                hits.append(rel)
        return hits


def build(name, extra, site_prefix="/", english=False, secret=True, fixed_url=False):
    work = Path(tempfile.mkdtemp(prefix="notey-login-"))
    config = {
        "baseURL": "https://notey.test" + site_prefix,
        "title": "login",
        "theme": THEME.name,
        "themesDir": str(THEME.parent),
        "defaultContentLanguage": "ja",
        "disableKinds": ["taxonomy", "term", "RSS"],
        "params": {"fonts": {"google": False}},
    }
    if english:
        config["languages"] = {"ja": {"weight": 1}, "en": {"weight": 2}}
    for key, value in extra.items():
        if key == "params":
            config["params"].update(value)
        else:
            config[key] = value
    guide = work / "content" / "guide"
    guide.mkdir(parents=True)
    (work / "hugo.json").write_text(json.dumps(config), encoding="utf-8")
    (work / "content" / "_index.md").write_text("---\ntitle: home\n---\n", encoding="utf-8")
    (guide / "_index.md").write_text("---\ntitle: guide\n---\n", encoding="utf-8")
    (guide / "open.md").write_text("---\ntitle: open\n---\nfor everyone\n", encoding="utf-8")
    if english:
        (guide / "open.en.md").write_text("---\ntitle: open\n---\nfor everyone\n", encoding="utf-8")
    if secret:
        (guide / "secret.md").write_text("---\ntitle: %s\n%s---\n%s\n" % (SECRET_TITLE, LOCK, SECRET_BODY), encoding="utf-8")
        # A login-only page at the top of the site. The menu of the header lists
        # what stands at the top (menu-roots.html), on every page: the public
        # edition must not name this one there.
        (work / "content" / "locked.md").write_text("---\ntitle: %s (top)\n%s---\n%s\n" % (SECRET_TITLE, LOCK, SECRET_BODY), encoding="utf-8")
    if fixed_url:
        # A URL fixed with a leading "/" is written once, at the same place for every edition.
        (work / "content" / "about.md").write_text("---\ntitle: about\nurl: /about/\n---\nfor everyone\n", encoding="utf-8")
    done = subprocess.run([HUGO, "--source", str(work), "--destination", str(work / "public")],
                          capture_output=True, text=True)
    assert done.returncode == 0, name + ": hugo failed\n" + done.stdout + done.stderr
    warned = [line for line in (done.stdout + done.stderr).splitlines() if "WARN" in line]
    if fixed_url:
        # Hugo reports that the editions share one target path. That is the case under test.
        warned = [line for line in warned if "Duplicate target paths" not in line]
    assert not warned, name + ": hugo warned\n" + done.stdout + done.stderr
    site = Site(name, work / "public")
    site.work = work
    site.check_clean()
    return site


def no_traces(site):
    for path in site.files():
        if path.suffix == ".html":
            text = path.read_text(encoding="utf-8")
            for trace in TRACES:
                assert trace not in text, "%s: %s in %s" % (site.name, trace, path.relative_to(site.root))


def main():
    sites = []
    try:
        # 1. No roles: a plain site. Nothing of the login feature is written.
        for name, extra in (("plain", {}), ("plain + showLogin", {"params": {"showLogin": True, "logoutURL": "/oauth2/sign_out"}})):
            site = build(name, extra, secret=False)
            sites.append(site)
            no_traces(site)
            assert len(list((site.root / "search").glob("ja.*.json"))) == 1, name + ": search index is not under /search/"
            assert not (site.root / "member").exists() and not (site.root / "guest").exists(), name + ": a role directory was written"
        print("PASS plain sites: no link, no attribute, no script, index under /search/")

        # 2. Roles without params.showLogin: no link, but the full index still
        #    lives in the full edition's directory.
        site = build("roles only", ROLES)
        sites.append(site)
        no_traces(site)
        assert SECRET_BODY in site.read("member/guide/secret/index.html") and not site.read("guide/secret/index.html"), "roles only: editions"
        assert not site.outside("member"), "roles only: login-only text outside /member/: %s" % site.outside("member")
        menu = re.compile(r'<nav class="hdr-sections".*?</nav>', re.S)
        full, public = menu.search(site.read("member/guide/open/index.html")), menu.search(site.read("guide/open/index.html"))
        assert full and 'href="/member/locked/"' in full.group(0), "roles only: the full edition's menu lacks the login-only page at the top"
        assert public and "locked" not in public.group(0) and 'href="/guide/"' in public.group(0), "roles only: the public edition's menu: %r" % (public and public.group(0))
        assert not site.read("member/search/index.ja.json"), "roles only: pointer written without showLogin"
        print("PASS roles without showLogin: no link, login-only text stays under /member/ (a page at the top is in the full edition's menu only)")

        # 3. Roles + showLogin, at the root and under a sub-path.
        for prefix in ("/", "/docs/"):
            root = prefix.rstrip("/")
            name = "login " + prefix
            site = build(name, dict(ROLES, params={"showLogin": True, "logoutURL": "/oauth2/sign_out"}), site_prefix=prefix)
            sites.append(site)
            assert not site.outside("member"), name + ": login-only text outside /member/: %s" % site.outside("member")
            pointer = root + "/member/search/index.ja.json"
            attrs, text = site.link("guide/open/index.html")
            assert text == "Login" and 'href="%s/member/guide/open/"' % root in attrs and 'data-login-check="%s"' % pointer in attrs, name + ": Login link: %r %r" % (attrs, text)
            assert 'data-search-login="%s"' % pointer in site.read("guide/open/index.html"), name + ": search pointer"
            attrs, text = site.link("member/guide/open/index.html")
            assert text == "Logout" and 'href="/oauth2/sign_out"' in attrs and "data-logout" in attrs, name + ": Logout link: %r %r" % (attrs, text)
            assert "data-search-login" not in site.read("member/guide/open/index.html"), name + ": full edition has a search pointer"
            for page in ("guide/open/index.html", "member/guide/open/index.html"):
                assert 'class="hdr-tools hdr-tools--login"' in site.read(page), name + ": small-screen marker on " + page
            index = json.loads(site.read("member/search/index.ja.json"))["index"]
            assert index.startswith(root + "/member/search/"), name + ": pointer target %r" % index
            assert SECRET_BODY in site.read(index[len(root) + 1:]), name + ": full index lacks the login-only page"
            assert "data-login-stay" in site.read("404.html"), name + ": 404 page"
        print("PASS roles + showLogin: Login / Logout, pointer, small-screen marker, sub-path")

        # 4. No logoutURL: the full edition shows no link.
        site = build("no logoutURL", dict(ROLES, params={"showLogin": True}))
        sites.append(site)
        assert site.link("guide/open/index.html")[1] == "Login", "no logoutURL: Login"
        assert site.link("member/guide/open/index.html") is None, "no logoutURL: Logout shown"
        assert "hdr-tools--login" not in site.read("member/guide/open/index.html"), "no logoutURL: marker without a link"
        print("PASS no logoutURL: no Logout")

        # 5. Two languages: one pointer per language, the same words.
        site = build("bilingual", dict(ROLES, params={"showLogin": True, "logoutURL": "/oauth2/sign_out"}), english=True)
        sites.append(site)
        attrs, text = site.link("en/guide/open/index.html")
        assert text == "Login" and 'href="/member/en/guide/open/"' in attrs and 'data-login-check="/member/search/index.en.json"' in attrs, "bilingual: %r %r" % (attrs, text)
        assert site.link("member/en/guide/open/index.html")[1] == "Logout", "bilingual: Logout"
        assert site.link("guide/open/index.html")[1] == "Login", "bilingual: default language"
        assert not site.outside("member"), "bilingual: login-only text outside /member/: %s" % site.outside("member")
        print("PASS bilingual: per-language pointer and links")

        # 6. A page whose URL is fixed with a leading "/": one file for every
        #    edition. Its "Login" must not point back at the page itself, and a
        #    logged-in visitor must stay (10.ui.js would otherwise reload the
        #    page again and again).
        site = build("fixed url", dict(ROLES, params={"showLogin": True, "logoutURL": "/oauth2/sign_out"}), fixed_url=True)
        sites.append(site)
        assert site.read("about/index.html") and not site.read("member/about/index.html"), "fixed url: expected one file at /about/"
        link = site.link("about/index.html")
        if link and link[1] == "Login":
            attrs = link[0]
            assert 'href="/about/"' not in attrs, "fixed url: Login links to the page itself: %r" % attrs
            assert 'href="/member/"' in attrs and "data-login-stay" in attrs, "fixed url: Login link: %r" % attrs
        ui = (THEME / "assets" / "js" / "10.ui.js").read_text(encoding="utf-8")
        assert "loginTarget.pathname === location.pathname" in ui, "fixed url: 10.ui.js may reload the open page"
        attrs, text = site.link("guide/open/index.html")
        assert text == "Login" and 'href="/member/guide/open/"' in attrs and "data-login-stay" not in attrs, "fixed url: ordinary page: %r %r" % (attrs, text)
        print("PASS fixed URL: Login does not link to the page itself, logged-in visitors stay")
    finally:
        for site in sites:
            shutil.rmtree(site.work, ignore_errors=True)


if __name__ == "__main__":
    main()
