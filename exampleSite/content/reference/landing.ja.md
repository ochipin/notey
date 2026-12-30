---
draft: false
title: "カードを並べたページ"
weight: 50
description: "サイドバーの無い、1 ページをまるごと使うレイアウト"
layout: landing
params:
  icon: "dashboard"
---

# カードを並べたページ

フロントマターに `layout: landing` を書いたページです。サイドバーと目次を表示せず、本文だけを、画面の幅いっぱいに表示します。本文の上には、パンくず（いまいる場所）だけが出ます。行き先をまとめる、入り口のページに向いています。

{{< section title="はじめる" icon="guide" variant="band" >}}
{{< card-grid >}}
{{< card title="導入する" icon="terminal" href="/guides/getting-started/" button="手順を見る" >}}
Notey を Hugo のサイトに入れる

{{< badge "はじめての方" >}} {{< badge text="約 5 分" kind="new" >}}

[先に、検索の仕組みを読む](/guides/search/)
{{< /card >}}
{{< card title="検索を使う" icon="search" href="/guides/search/" button="使い方を見る" >}}
ビルドだけで使える全文検索

{{< badge "すべての方" >}}
{{< /card >}}
{{< card title="よくある質問" icon="help" href="/faq/" button="質問を探す" >}}
つまずきやすい所を、質問から探す

{{< badge "困ったとき" >}}
{{< /card >}}
{{< /card-grid >}}
{{< /section >}}

{{< section title="書き方を調べる" icon="edit" variant="band" more="/reference/" moreText="リファレンスの一覧" >}}
{{< card-grid >}}
{{< card title="ショートコード" icon="code" href="/reference/shortcodes/" button="表示例を見る" >}}
ノート・タブ・タイムライン・チェックリスト

{{< badge "書く方" >}}
{{< /card >}}
{{< card title="画像" icon="overview" href="/reference/images/" button="表示例を見る" >}}
自動リサイズ・WebP・ライトボックス

{{< badge "書く方" >}}
{{< /card >}}
{{< /card-grid >}}
{{< /section >}}

{{< section title="このページの書き方" icon="docs" variant="band" >}}

ページのタイトルは、レイアウトが表示しないので、本文に `# カードを並べたページ` と書いています。1 つめの節と、その中のカードは、次のように書いています。

```markdown
---
title: "カードを並べたページ"
layout: landing
---

# カードを並べたページ

{{</* section title="はじめる" icon="guide" variant="band" */>}}
{{</* card-grid */>}}
{{</* card title="導入する" icon="terminal" href="/guides/getting-started/" button="手順を見る" */>}}
Notey を Hugo のサイトに入れる

{{</* badge "はじめての方" */>}} {{</* badge text="約 5 分" kind="new" */>}}

[先に、検索の仕組みを読む](/guides/search/)
{{</* /card */>}}
{{</* /card-grid */>}}
{{</* /section */>}}
```

- `section` の `variant="band"` は、見出しの行を色の付いた帯にします。`icon` は見出しの前のアイコン、`more` と `moreText` は、帯の右のリンクです。
- `card` の `button` は、右下のボタンの文字です。`href` と一緒に書きます。ボタンを書いたカードは、ボタンを押したときだけ、`href` の行き先へ進みます（`button` を書かないカードは、カードのどこを押しても進みます）。本文に書いたリンクは、そのリンクの行き先へ進みます。
- カードの文の量が違っても、同じ行のカードのボタンは、下にそろいます。
- `layout: landing` は、フォルダ（`_index.md`）にも書けます。中のページの一覧は、自動では表示しません。

{{< /section >}}
