# Theme regression checks

Normal theme use needs no Node.js build step. The optional browser checks
require Hugo 0.173.0, Node.js, Playwright and Chromium.

With Playwright installed and its Chromium downloaded, run from the theme:

```sh
node scripts/check-offline-rendering.cjs
python3 scripts/check-vendor-assets.py
node scripts/check-search.cjs
node scripts/check-navigation.cjs
node scripts/check-fragment.cjs
node scripts/check-tasklist.cjs
node scripts/check-table-in-box.cjs
node scripts/check-card-links.cjs
node scripts/check-landing.cjs
node scripts/check-credits.cjs
```

If the test tools are installed elsewhere, `NOTEY_PLAYWRIGHT` can point to
the Playwright or playwright-core module, `NOTEY_BROWSER` to a Chromium
executable, and `NOTEY_HUGO` to a Hugo executable. The browser defaults to
Playwright's Chromium. Nothing is installed or downloaded by these scripts.

The rendering check builds a temporary multilingual site under `/review/`.
All assets are served from the generated files using browser request routing;
external requests are blocked and fail the check. It covers local fonts and
Mermaid chunks, math and nested shortcodes, literal code, multiple diagram
types, explicit ELK, math labels, inline formulas without scrollbars or clipping,
invalid-diagram isolation, theme switching, and mobile/desktop overflow.
The intentionally invalid diagram in the fixture must show a readable error
while subsequent diagrams still render.

The temporary site is deleted after the check. The vendor check is offline
and verifies provenance records, licenses, resource references and checksums.

The search check builds a temporary multilingual site with Hugo's search
index, then checks article counts, up to three matching heading links per
article, pagination, keyboard navigation, stale searches, Japanese searches
from the middle of a word, and heading navigation into tabs and collapsed
details. The index download is also replaced with a generated index, delayed
or failed, to check retries, stale queries and empty results predictably.

The fragment check builds one page with long text, a tab group, a collapsed
details element and a code block with line anchors, and follows links to each of
them. The target must be opened and land beneath the header; a target in a table
wider than the page must come into view sideways. Reloading the page
must leave readers where they were instead of taking them back to the heading in
the address bar, and must open again what the link had opened. When the page is
shown in a frame on another site, only the framed page may scroll.

The checklist check builds pages with Markdown task lists (`- [x]` / `- [ ]`):
tight, loose, nested and numbered, mixed with ordinary items, in note boxes
and in the large panel of the `news` shortcode. In the
light and the dark theme, a box must show its mark instead of a bullet, stand
beside the first line of its text without touching it, and be readable on its
background. Ordinary items must keep their own marks.

The table check builds a page with the same table on the page, in every kind
of note box (`> [!NOTE]` …), in a quote inside a note, in a quote, in a card
and in the large panel of the `news` shortcode. In the light and the dark
theme, the rows of a table must be painted with the page background, so that
the color of a note does not show through them; in the dark panel a table keeps
the panel's colors. The header, every cell, inline code and links must be
readable on what is painted behind them.

The card link check builds a page with cards that are links (`href`) and have
another link in their text, as ordinary cards, without a title and as cards
for the home page (`variant="feature"`). Until 2026-12-28 such a card was an
`<a>` around everything; a link inside a link is not valid HTML, and the browser
split the card into several boxes. The generated HTML must have no link inside
a link; every card must be one box that holds its own text and links; a click
on the text of the card opens the page of the card and a click on the inner
link opens the page of that link; the Tab key reaches both, and the card shows
the focus around itself; a card without a title still has a link with a name.
A second page holds cards with lists, a badge and a heading in their text: a
click on an item of a list, on its bullet, on the badge or on the heading opens
the page of the card as well (until 2026-12-29 the items of a list, which are
positioned to carry their bullets, lay above the link of the card, and a click
on them did nothing), and a link inside an item opens its own page. A card
with `button` is no link as a whole: only its button opens the page.

The landing check has two parts. `python3 scripts/check-landing.py` needs only
Hugo and Python. It builds sites in one language at the root and in two under
`/docs/` and reads the generated HTML: a page and a folder with
`layout: landing` get the frame of the home page (no sidebar, title, table of
contents or previous/next links) while every other page keeps its own, and a
folder with the layout lists nothing by itself; every page but the home page
has the breadcrumbs, link by link in the language of the reader, and on a page
with the layout they stand above the text (until 2026-12-30 such a page had
none: it looks like the home page, but it is not the home page); a `section`
without the new arguments is written exactly as before, `icon` and `more` add
the heading row, `variant="band"` makes it a band, and a call-to-action shows
neither; a `card` with `button` shows the button once, after its text, and
the button is its only link (the card is no link as a whole); `button` without
`href` stops the build and names the mistake; links lead to the page in the language of the reader.
`node scripts/check-landing.cjs` looks at such a page in a browser, in the
light and the dark theme: the width of the home page and no sidebar; the
breadcrumbs between the header and the text (above the hero, when the page
starts with one), starting where the text starts, and none on the home page;
the words of the breadcrumbs, here and on an ordinary page, readable on the
page behind them (4.5:1 or more; until 2026-12-30 the links stood at 4.2:1 in
the light theme), with the page itself in another color than the links; the icon,
the heading and the link of a band on one line; cards of a row equally high
with their buttons level at the bottom right, however much text a card has;
the icon at the left of the title and the text; a click on the button opens
the page while clicks on the text and the edge of the card do nothing, and a
link in the text and the link of the band open their own pages; the order of
the Tab key, which stops at the button; readable words on the
button, the band and the labels; and a narrow screen, where the cards stand
below each other and the menu button opens the list of the site.

The storage link check (`python3 scripts/check-storage-links.py`) needs only
Hugo and Python. It builds small sites and checks that paths starting with
`params.storage.prefix` get `params.storage.base` in front (from the site
configuration or from `HUGO_PARAMS_STORAGE_BASE`), that other paths are left
alone, and that an empty base keeps the files under the site's `baseURL`.

The news check (`python3 scripts/check-news.py`) needs only Hugo and Python.
It builds sites with a news folder (`layout: news`), categories and more
articles than fit on one list page, in one language at the root and in two
under `/docs/`. It checks Hugo's pagination and the order by date, the year
headings, the category tabs and their counts, that a category shows the same
list without a setting, that the sidebar of a news folder lists categories and
no articles while other folders are unchanged, the line above an article's
title, the older and newer article, and the `news` shortcode with its three
ways to a summary (above `<!--more-->`, description, first paragraph). It also
covers `params.news.newDays` and `newBy`. It also reads the sample site
(`exampleSite/content`): the first `<!--more-->` of a file must stand on a line
of its own, because Hugo cuts the article there even inside inline code. Whether "NEW" is shown is decided in
the browser and is not part of this check.

The FAQ check (`python3 scripts/check-faq.py`) needs only Hugo and Python.
It builds an FAQ folder (`layout: faq`) in one and in two languages and reads
the generated HTML: the questions in the order of their weights, the short
answer (above `<!--more-->`, else the description, else the first paragraph),
the link to a question's page only when the page has more, the kinds, the
way back, and the sidebar.

The timeline check (`python3 scripts/check-timeline.py`) needs only Hugo and
Python. It builds pages with the `timeline` and `event` shortcodes in one and
in two languages and reads the generated HTML: the events newest first however
they were written, with the numbers of the time compared as numbers, events
with the same time, times that cannot be compared (the written order and a
warning from Hugo), `sort=false`, the newest event and the fold of the earlier
ones with their count, `open=true`, the color from `kind` or from the status
word, time and status written as text, Markdown and other shortcodes in an
event, an event outside a timeline, a timeline inside another shortcode, and
that a wrong `kind` stops the build.

The card check (`python3 scripts/check-card.py`) needs only Hugo and Python.
It builds cards with and without `icon` and `title`, alone, in a `card-grid`
and as cards for the home page (`variant="feature"`), and reads the generated
HTML: a card shows an icon only when the page asks for one, and a card with
neither an icon nor a title has no heading row. It also builds cards with
several badges and icons in one line of their text, with Goldmark's default
`unsafe=false`: Hugo indents what a shortcode without inner text prints when
only white space stands before it, and until 2026-12-29 the second of two
badges with a space between them was dropped with a warning. Every badge and
icon must stand in its line, and no mark of the theme may be left in the page.

The alert check (`python3 scripts/check-alerts.py`) needs only Hugo and
Python. It builds pages with note boxes written as alerts (`> [!NOTE]`,
`> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]`) and reads the
generated HTML: the color, the icon and the heading of each, a heading written
after the mark, a mark in lower case, an unknown mark, what a box may contain
(paragraphs, code, lists, task lists, a shortcode in the text), a box in a list
item and inside `card`, `tab`, `steps` and `event`, and that an ordinary quote
stays a quote. The four shortcodes that showed the same boxes until 2026-12
(`info`, `tips`, `warning`, `danger`) must stay removed: no file of them is
left, and a page that still uses one stops the build with a message naming it.

The relative link check (`python3 scripts/check-relative-links.py`) needs only
Hugo and Python. A relative Markdown link (`../other/`, `file.pdf`) must lead to
the same place wherever the content is shown: the fixture prints an article's
summary on the home page and compares the links there with those on the article
itself, at the site root and under `/docs/`, in one and in two languages. Paths
from the site root, fragments, queries, URLs with a scheme and destinations that
are not URLs must stay as they were, and so must `button` and menu entries
(a path without a leading `/` is a path from the site root there).

The login check (`python3 scripts/check-login.py`) needs only Hugo and Python.
It builds small sites with and without Hugo roles. A site without roles must
get no link, attribute or script of the login feature and keep its search index
under `/search/`. A site with a login-only edition and `params.showLogin` must
get "Login" on the public edition and "Logout" on the full edition (also under
a sub-path and in two languages), and nothing of a login-only page may be
written outside the full edition's directory. Any `ZgotmplZ` in the output
fails the check.

The navigation check builds a multilingual site with many categories and a long
site title. It checks header overflow, mouse-wheel and keyboard navigation,
localized links, and the mobile drawer on home, article, taxonomy, and 404 pages.
It also checks what the menu of the header lists: the folders and the pages at
the top of the site by weight, none of what says `params.navigation.main: false`
(a page and a folder, which are published as before), a page that `menus.main`
names once, and that any other value of `navigation.main` stops the build. An
article at the top of the site has no tree and no previous / next links, its
text stands in the middle of the page (with and without "On this page"), and the
drawer of a narrow screen lists the menu only; an article in a folder keeps its
tree and those links.

The pager check needs only Python 3 and Hugo 0.173.0 or later:

```sh
python3 scripts/check-pager.py
```

It builds temporary sites with no articles, one-article sections, empty nested
sections, and articles mixed with empty and populated sections. It checks that
the flattened result contains only pages, follows section/page weights, and
produces exact first/middle/last previous/next links without crossing top-level
sections. Japanese-only and bilingual sites cover language-specific ordering
and URLs with `/review/` as a base path, both with and without a language prefix
for the default language. Set `NOTEY_HUGO` to select another Hugo executable.
Successful fixtures are removed; failed fixtures are retained for inspection.

The credits check verifies that article HTML contains only a lightweight dialog
shell, with no embedded notice links. The shared language-specific fragment is
requested only when opened and reused within the page. It covers delayed
responses, closing/reopening while loading, retry after HTTP/invalid
content failures, all published notice links, focus and Escape behavior, search
state preservation, and mobile/light/dark layouts. It runs under a base path in
Japanese and English, plus a Japanese-only site at the root.

The image path check also needs only Python 3 and Hugo:

```sh
python3 scripts/check-image-paths.py
```

It generates temporary PNGs and uses a bundled font to check 240-character
image names, deep page bundles, same-named images with different content,
shared translation resources, and global assets. It verifies that processed
image URLs and Hugo's actual image cache paths stay short, while original
files, Markdown, lightbox links, query strings and image fragments are preserved.
Responsive variants and small images are covered. Generated OGP filenames must
remain stable across cold/warm builds and distinct for pages whose old names
collided. Japanese-only root and bilingual `/review/` sites are built offline.
These checks run on the current host; they do not certify Windows Explorer's
path limits for the original source files or the overall site directory.
