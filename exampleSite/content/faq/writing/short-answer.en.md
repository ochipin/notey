---
draft: false
title: "Why do some questions have \"Read more\" and others do not?"
weight: 20
description: "Only an article that has more to say gets the link. A question that ends with its short answer does not."
---
The short answer shown in the list is decided in this order:

1. The text above the divider (shortcodes are shown as well)
2. Without a divider, the `description` of the article
3. Without either, the first paragraph of the text

"Read more" is shown only for an article that has something to read beyond the short answer.

| How it is written | Short answer | "Read more" |
|:--|:--|:--|
| A divider, and text below it | Above the divider | Shown |
| No divider, a `description` and a text | The `description` | Shown |
| A text of one paragraph only | That paragraph | Not shown |

This article is written the second way. The list shows the `description`, and this text is shown only on the page of the article.
