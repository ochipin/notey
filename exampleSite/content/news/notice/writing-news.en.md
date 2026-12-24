---
draft: false
title: "How to write news"
date: 2026-12-21T10:00:00+09:00
---
Put articles in a folder and they appear in the list, under their category and in the latest news on the home page. This article is the sample.

{{< card title="Everything up to here is shown in the latest news" icon="star" >}}
{{< actions >}}
{{< button href="/news/" >}}All news{{< /button >}}
{{< button href="/reference/shortcodes/" >}}Shortcodes{{< /button >}}
{{< /actions >}}
{{< /card >}}

<!--more-->

Everything below is shown on the article page only.

## Prepare the folder

Set `layout: news` in the `_index.md` of the folder that holds the news.

```text {title="content"}
content/
  news/
    _index.md          # set layout: news
    notice/
      _index.md        # a category (title is its name, weight its position)
      writing-news.md  # an article
    release/
      _index.md
```

```yaml {title="content/news/_index.md"}
---
title: "News"
layout: news
---
```

The page of this folder becomes the list, newest first. Above 20 articles it is split into pages.

## Categories

A folder directly below the news folder is a category. Its `_index.md` only needs a `title` (the name of the category) and a `weight` (its position).

- The list gets a tab for each category, with the number of articles.
- On a multilingual site, the `title` in `_index.en.md` is the name of the category in that language.
- An article placed outside the category folders is shown under "All" only.
- The left sidebar lists the categories and their counts, not the articles.

## Write an article

Give the article a `date`. It decides the order of the list, the date shown and "NEW".

```markdown {title="content/news/notice/writing-news.md"}
---
title: "How to write news"
date: 2026-12-21T10:00:00+09:00
---
The text and shortcodes written here are shown in the large panel of the latest news.

<!--more-->

Everything below is shown on the article page only.
```

What the large panel shows is decided in this order:

1. the text above `<!--more-->` (shortcodes included)
2. without `<!--more-->`, the `description` of the article
3. without either, the first paragraph of the text

{{< warning >}}
Write `<!--more-->` exactly like this, without spaces. `<!-- more -->` does not divide the article.

The first `<!--more-->` of an article is the divider, even when it stands inside code. Do not write these characters in the text of an article that has no divider.
{{< /warning >}}

## Show the latest news on the home page

Write this shortcode in the text of the home page (or any page).

```markdown
{{</* news section="/news" */>}}
```

The newest article is shown in the large panel and the next 3 on the right. `count` changes how many are listed on the right, `title` changes the heading.

It is not only for news. Any folder of articles you want newest first — technical notes, guides, a release log — works the same way: write that folder in `section`. The links to the list are named after the folder: with the title "Notes" they read "See all in Notes" and "Back to Notes".

## Settings for "NEW"

"NEW" is shown for 30 days from the `date` of the article. Change it in the `hugo.yaml` of the site.

```yaml {title="hugo.yaml"}
params:
  news:
    newDays: 30    # days "NEW" is shown; 0 turns it off
    newBy: date    # date (published) or lastmod (updated)
```

The browser decides when the page is opened, so "NEW" disappears on time without rebuilding the site.
