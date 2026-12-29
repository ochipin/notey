# Third-Party Notices

Notey's own code is licensed under the [MIT License](LICENSE). The icon
artwork and the font derived from it are licensed under Apache License 2.0;
the theme's MIT license does not replace those terms. Bundled diagram and
mathematics and search assets retain the licenses described below.

The footer and search dialog open a shared "Licenses & credits" dialog.
Its contents are loaded on demand from a fingerprinted HTML fragment in the
published `credits/` directory, one per language. Include this directory when
deploying the generated site. Each article contains only the dialog shell.
The loaded content links to the published license texts, notices, and source records for
the components below, including individual dependency notices. Notey's own
MIT license is also published as `licenses/notey/LICENSE.txt`. The dialog
does not replace the original notices or resolve distribution requirements.

## Google Material Symbols Rounded

Attribution: Google, Material Symbols.

- Project: https://github.com/google/material-design-icons
- Official guide: https://developers.google.com/fonts/docs/material_symbols
- Upstream revision: `40a7a292a79d9394157e1ea24f83d52d5e17c556` (2026-09-11)
- Upstream license: [Apache License 2.0](https://github.com/google/material-design-icons/blob/40a7a292a79d9394157e1ea24f83d52d5e17c556/LICENSE)
- Included license: [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
- Unmodified upstream SVGs: [icons/material-symbols/svg/](icons/material-symbols/svg/)
- Source URLs, SHA-256 checksums, variants, and name/codepoint mappings:
  [icons/material-symbols/manifest.json](icons/material-symbols/manifest.json)

Every one of the 62 bundled icon glyphs is built from an official Google SVG
at the pinned revision above. These assets replace the former mixed-source
font in full; no outlines from that font are reused. Historical shape
comparisons are not the provenance record for the replacement font.

## Bundled font and modifications

- File: `static/fonts/icomoon.woff`
- Font name: Notey Material Symbols
- Generator: FontTools 4.65.0, using [scripts/build-icons.py](scripts/build-icons.py)
- Contents: 62 icons in U+E900 through U+E941, excluding U+E916, U+E917,
  U+E91D, and U+E91E
- SHA-256: `bccf3e7083a0c4472ea0b4625b813bc1361435cc9f7fb2ec82c48d743c0397bc`
- CSS names and codepoints: `assets/css/80.icons.css`

Modified by the Notey contributors on 2026-09-16: selected SVG artwork was
converted into font outlines, scaled to 1024 units per em, and transformed
from SVG coordinates to the font's upward Y axis. The font uses an ascent of
960 and a descent of -64, normalized metrics, and TrueType-compatible curves.
The glyphs were assigned Notey's existing private-use codepoints and packed
into a WOFF file. Source SVG files are preserved without modification.

Modified by the Notey contributors on 2026-12-29: fourteen icons were added from
the same upstream revision and converted in the same way. Their SVGs were
retrieved on 2026-12-29 and are recorded in the manifest like the others.

| Codepoint | Material symbol | CSS names |
|:--|:--|:--|
| U+E934 | `database_search` | `database-search` |
| U+E935 | `database_upload` | `database-add` |
| U+E936 | `database_off` | `database-off` |
| U+E937 | `person` | `user`, `person`, `people` |
| U+E938 | `person_add` | `user-add`, `person-add`, `people-add` |
| U+E939 | `person_search` | `user-search`, `person-search`, `people-search` |
| U+E93A | `person_edit` | `user-edit`, `person-edit`, `people-edit` |
| U+E93B | `person_check` | `user-check`, `person-check`, `people-check` |
| U+E93C | `person_cancel` | `user-remove`, `person-remove`, `people-remove`, `user-delete`, `person-delete`, `people-delete` |
| U+E93D | `lock` | `password`, `lock` |
| U+E93E | `group` | `group` |
| U+E93F | `group_add` | `group-add` |
| U+E940 | `group_remove` | `group-remove`, `group-delete` |
| U+E941 | `group_search` | `group-search` |

The 48 existing glyphs, names, and codepoints are unchanged. The CSS name
`calendar` was added as a second name for `date` (U+E91A, `calendar_month`);
no glyph was added for it.

The `icomoon.woff` filename and CSS family name `icomoon` are retained for
compatibility. The replacement font is generated with FontTools, not IcoMoon.
Existing icon names and aliases are retained. Proxmox (U+E916), Tux/Linux
(U+E917), Docker (U+E91D), and Windows (U+E91E) remain excluded.

## Rebuilding and checking the font

From the theme directory, with Python 3 and a virtual environment activated:

```sh
python3 -m pip install -r scripts/requirements-icons.txt
python3 scripts/build-icons.py
python3 scripts/build-icons.py --check
```

The build uses the bundled SVGs. The check runs offline and verifies the
recorded source checksums and reproducibility of the bundled font. To write
a comparison build elsewhere, use `--output /tmp/notey-check.woff`.

## Distribution

Apache License 2.0 permits use in commercial applications subject to its
terms, including preservation of the license and applicable notices. When
distributing the theme, an application containing it, or generated sites
containing the font, retain the corresponding license, attribution, and
modification notices. This does not change the MIT license of Notey's own
code or grant trademark rights.

Hugo publishes `static/fonts/NOTICE.txt`, `static/fonts/icon-sources.json`,
and `static/fonts/LICENSES/` alongside the font as `fonts/NOTICE.txt`,
`fonts/icon-sources.json`, and `fonts/LICENSES/`, relative to the site's base
URL. The published JSON preserves the per-icon source record. The license
text there is identical to the copy in `LICENSES/`. Keep these files with
redistributed copies of the font.


## Mermaid 12.4.1 and bundled dependencies

- Unmodified official ESM distribution: [static/vendor/mermaid/12.4.1/](static/vendor/mermaid/12.4.1/)
- Mermaid license: [MIT](LICENSES/Mermaid-MIT.txt)
- Complete notices and source availability: [NOTICE.txt](static/vendor/mermaid/12.4.1/NOTICE.txt)
- Exact dependency versions, source URLs, and archive checksums: [PROVENANCE.json](static/vendor/mermaid/12.4.1/PROVENANCE.json)
- Original dependency licenses and notices: [LICENSES/](static/vendor/mermaid/12.4.1/LICENSES/)

The included libraries use MIT, ISC, BSD-3-Clause, Apache-2.0, EPL-1.0,
and EPL-2.0 licenses. DOMPurify's Apache-2.0 option is used. elkjs and the
Eclipse Layout Kernel are published as "EPL-2.0 OR GPL-3.0-or-later"; their
EPL-2.0 option is used. Mermaid itself is MIT-licensed, but that does not
relicense the embedded dependencies. ELK/elkjs and Eclipse runtime
components retain their Eclipse licenses; the notice identifies their
corresponding source repositories, release archives, and Maven source
JARs. The original upstream notices are preserved. Notey does not modify
the vendor code.

## KaTeX 0.18.4 stylesheet and fonts

- Unmodified official distribution assets: [static/vendor/katex/0.18.4/](static/vendor/katex/0.18.4/)
- CSS/code: [MIT License](LICENSES/KaTeX-MIT.txt), Khan Academy and contributors
- Fonts: [SIL Open Font License 1.1](LICENSES/OFL-1.1.txt)
- Font copyright and Reserved Font Names: [FONT-NOTICES.txt](static/vendor/katex/0.18.4/FONT-NOTICES.txt)
- Scope and distribution notice: [NOTICE.txt](static/vendor/katex/0.18.4/NOTICE.txt)
- Source and checksums: [PROVENANCE.json](static/vendor/katex/0.18.4/PROVENANCE.json)

The font notices are read from the original font files rather than inferred
from the npm package's MIT license field. The fonts are unchanged. This
stylesheet matches the KaTeX version embedded in Hugo 0.173.0. Mermaid's
own bundled KaTeX JavaScript version is recorded separately in its manifest.

Hugo publishes both versioned vendor directories, including their notices,
licenses, provenance, and file manifests. Retain those files when packaging
the theme, an application using it, or a generated site. The licenses of
Notey's own source code and of each bundled component remain distinct.

## MiniSearch 7.2.0 search

- Unmodified official ES module build: [static/vendor/minisearch/7.2.0/minisearch.js](static/vendor/minisearch/7.2.0/minisearch.js)
- Copyright: 2022 Luca Ongaro
- License: [MIT](LICENSES/MiniSearch-MIT.txt)
- Published license copy: [LICENSE](static/vendor/minisearch/7.2.0/LICENSE)
- Source and checksums: [PROVENANCE.json](static/vendor/minisearch/7.2.0/PROVENANCE.json)

MiniSearch has no runtime dependencies. Hugo generates the search index JSON
(`search/<language>.<hash>.json`) at build time, and the browser loads the
module and the index on the first search. No separate indexing command is
needed. Hugo publishes the versioned vendor directory, including its license
and provenance; keep those files when distributing the generated site.

## Checking and updating the bundled assets

Run `python3 scripts/check-vendor-assets.py` from the theme directory. The
check is offline and verifies every recorded file, all Mermaid ESM imports,
all CSS font URLs, dependency license records, the KaTeX font notices, and
the MiniSearch module.

Updates are deliberate: obtain the exact official npm release, verify its
archive integrity, copy its ESM import closure or CSS/font assets without
modification, audit its released source maps and any prebundled components,
and refresh all notices and manifests. Do not replace only Mermaid's entry
file or assume that a new release has the same dependencies. Match KaTeX CSS
to Hugo's embedded renderer (`hugo env`), then verify diagrams, formulae,
light/dark mode, and operation with external network requests blocked.

When a component or its notice inventory changes, update its entry and
dependency links in `layouts/_partials/credits-content.html` as well. Keep
`static/licenses/notey/LICENSE.txt` identical to the theme's `LICENSE`.
