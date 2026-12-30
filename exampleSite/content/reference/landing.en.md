---
draft: false
title: "A page of cards"
weight: 50
description: "A layout without the sidebar that uses the whole page"
layout: landing
params:
  icon: "dashboard"
---

# A page of cards

This page has `layout: landing` in its front matter. It shows no sidebar and no table of contents, only its text, across the whole width. Above the text stand only the breadcrumbs, which tell where the page is. Use it for a page of entrances that leads readers to where they want to go.

{{< section title="Get started" icon="guide" variant="band" >}}
{{< card-grid >}}
{{< card title="Install" icon="terminal" href="/guides/getting-started/" button="See the steps" >}}
Add Notey to a Hugo site

{{< badge "Newcomers" >}} {{< badge text="About 5 min" kind="new" >}}

[Read how the search works first](/guides/search/)
{{< /card >}}
{{< card title="Use the search" icon="search" href="/guides/search/" button="See how" >}}
Full-text search from the Hugo build alone

{{< badge "Everyone" >}}
{{< /card >}}
{{< card title="FAQ" icon="help" href="/faq/" button="Find a question" >}}
Start from the questions people ask

{{< badge "When you are stuck" >}}
{{< /card >}}
{{< /card-grid >}}
{{< /section >}}

{{< section title="Look up how to write" icon="edit" variant="band" more="/reference/" moreText="All of the reference" >}}
{{< card-grid >}}
{{< card title="Shortcodes" icon="code" href="/reference/shortcodes/" button="See examples" >}}
Notes, tabs, timelines and checklists

{{< badge "Writers" >}}
{{< /card >}}
{{< card title="Images" icon="overview" href="/reference/images/" button="See examples" >}}
Resizing, WebP and the lightbox

{{< badge "Writers" >}}
{{< /card >}}
{{< /card-grid >}}
{{< /section >}}

{{< section title="How this page is written" icon="docs" variant="band" >}}

The layout does not show the title of the page, so the text begins with `# A page of cards`. The first section and its first card are written like this:

```markdown
---
title: "A page of cards"
layout: landing
---

# A page of cards

{{</* section title="Get started" icon="guide" variant="band" */>}}
{{</* card-grid */>}}
{{</* card title="Install" icon="terminal" href="/guides/getting-started/" button="See the steps" */>}}
Add Notey to a Hugo site

{{</* badge "Newcomers" */>}} {{</* badge text="About 5 min" kind="new" */>}}

[Read how the search works first](/guides/search/)
{{</* /card */>}}
{{</* /card-grid */>}}
{{</* /section */>}}
```

- `variant="band"` of `section` turns the heading row into a colored band. `icon` is the icon before the heading; `more` and `moreText` are the link at the right of the band.
- `button` of `card` is the text of the button at the bottom right. Write it together with `href`. A card with a button leads to `href` only when the button is pressed (a card without `button` leads there from every place on it); a link written in the text leads where it says.
- The buttons of the cards in a row stay level, however much text a card has.
- `layout: landing` also works for a folder (`_index.md`). The pages in it are not listed automatically.

{{< /section >}}
