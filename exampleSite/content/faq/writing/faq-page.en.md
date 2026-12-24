---
draft: false
title: "How do I make an FAQ page?"
weight: 10
---
Ask for `layout: faq` in the `_index.md` of a folder, and write one article for each question. The title of the article is the question, its text the answer.

<!--more-->

## Prepare the folder

```text {title="content"}
content/
  faq/
    _index.md            # asks for layout: faq
    setup/               # a folder directly below = a kind of question
      _index.md          # title is the name of the kind, weight its position
      requirements.md    # one question = one article
    writing/
      _index.md
      faq-page.md
```

```yaml {title="content/faq/_index.md"}
---
title: "FAQ"
layout: faq
---
```

## Write a question

```markdown {title="content/faq/writing/faq-page.md"}
---
title: "How do I make an FAQ page?"
weight: 10
---
What is written here is the short answer shown in the list.

<!--more-->

What follows is shown only on the page of this article.
```

- **Question**: the `title` of the article.
- **Short answer**: the text above the divider. Shortcodes are shown as well.
- **Read more**: only an article that has more to say gets a link to its page.
- **Order**: by `weight`, not by date. All questions are shown on one page.

## Kinds of questions

A folder directly below the FAQ folder is a kind of question. The list gets a heading for each kind and a button (with a count) that leads to it. The sidebar lists the kinds and their counts, not the questions.
