---
draft: false
title: "FAQ のページは、どうやって作りますか？"
weight: 10
---
フォルダの `_index.md` に `layout: faq` を指定して、質問ごとに記事を 1 つ書きます。記事のタイトルが質問、本文が答えになります。

<!--more-->

## フォルダを用意する

```text {title="content"}
content/
  faq/
    _index.md            # layout: faq を指定する
    setup/               # 直下のフォルダ = 質問の種類
      _index.md          # title が種類の名前、weight が並び順
      requirements.md    # 質問 1 つ = 記事 1 つ
    writing/
      _index.md
      faq-page.md
```

```yaml {title="content/faq/_index.md"}
---
title: "よくある質問"
layout: faq
---
```

## 質問を書く

```markdown {title="content/faq/writing/faq-page.md"}
---
title: "FAQ のページは、どうやって作りますか？"
weight: 10
---
ここに書いた文章が、一覧に出る短い答えです。

<!--more-->

ここから下は、この記事のページにだけ表示されます。
```

- **質問**: 記事の `title` です。
- **短い答え**: 本文の区切りより上です。ショートコードも表示します。
- **詳しく見る**: 続きのある記事にだけ、記事のページへのリンクが付きます。
- **並び順**: 日付ではなく、`weight` の順です。全部の質問を、1 ページに表示します。

## 種類を分ける

FAQ のフォルダの直下にフォルダを作ると、それが質問の種類になります。一覧に、種類ごとの見出しと、そこへ移るボタン（件数つき）が付きます。左のサイドバーには、質問ではなく、種類と件数だけが並びます。
