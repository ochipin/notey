# Notey v2

ドキュメント専用サイトのための Hugo テーマ。Starlight 系のレイアウト（左サイドバー + 本文 + 右目次）を、素の CSS / JavaScript だけで構成しています。

- **トップページ** — ヒーロー、スペック帯、カード、段組み、CTA を Markdown とショートコードで自由に組み立て
- **お知らせ** — 日付順の一覧（ページ送り・年ごとの見出し）、フォルダで分けるカテゴリ、「NEW」、トップページ用の新着
- **全文検索（MiniSearch）** — 記事の総件数、一致した見出しを記事ごとに最大3件表示。Ctrl/⌘ + K、`/`、キーボード操作、日本語対応
- **多言語（i18n）** — `/ja/` `/en/` のサブディレクトリ構成、言語切替
- **バージョン切替** — `params.versions` からドロップダウンを生成。`params.showVersion` で表示切替
- **ライト / ダーク** — 初回は OS 設定、以降は localStorage、切替時に Mermaid も再描画
- **モバイル** — 左からのドロワー、スクリム、リンク選択で自動クローズ
- **画像** — 段幅に自動リサイズ + WebP srcset + 遅延読み込み + クリックで拡大ライトボックス
- **コードブロック** — 言語ラベル、タイトル、コピーボタン、Chroma のライト/ダーク配色
- **ショートコード** — 注意書き・カード・タブ・手順・動画に加え、ヒーロー・段組み・ボタン・フォルダの新着・タイムラインなど全25種類
- **Mermaid** — v12.4.1 を同梱し、図のあるページだけローカルから遅延読み込み
- **数式** — LaTeX 記法を Hugo 内蔵の KaTeX でビルド時に描画。CSS・フォントも同梱
- **OG 画像** — 背景画像とフォントを配置するとページごとに自動生成、または既定画像

## 必要環境

| ツール | バージョン |
|:--|:--|
| Hugo | v0.173.0 以上（extended 不要） |
| Git | 更新日時の表示（`enableGitInfo`） |

Hugo v0.173.0 で動作を確かめています。それより前のバージョンは、対応の対象外です（v0.166.0 で導入された `return` の仕様を使用しているため、v0.162.0 など、v0.166.0 より前のバージョンでは、ビルドできません）。

Hugo v0.173.0 から、サイトの設定の古い書き方（`languageCode`・`languageName`・`languageDirection`）は、エラーになります。`locale`・`label`・`direction` で書いてください。

## 導入

### Hugo Modules

```bash
hugo new site mydocs && cd mydocs
git init && hugo mod init github.com/you/mydocs
```

```yaml
module:
  imports:
    - path: github.com/ochipin/notey
```

```bash
hugo mod tidy
hugo server --bind 0.0.0.0
```

### themes/ 直置き

```bash
git submodule add https://github.com/ochipin/notey themes/notey
```

```yaml
theme: notey
```

設定の実例は `exampleSite/hugo.yaml` を参照してください。

### 日本語だけで使う場合

`exampleSite/hugo.yaml` は日英の多言語サンプルです。日本語だけを `/` 以下に公開する場合は、`languages` の `en` を削除し、次のように設定してください。

```yaml
defaultContentLanguage: ja
defaultContentLanguageInSubdir: false
disableLanguages: [en]  # 同梱の英語コンテンツを公開しない
languages:
  ja:
    label: 日本語
    locale: ja-JP
    weight: 1
```

`exampleSite` の英語ファイルを残す場合は、`disableLanguages: [en]` も指定します。英語ファイルをすべて削除済みなら、この指定は不要です。

日本語だけでも `/ja/` 配下に統一したい場合は、`defaultContentLanguageInSubdir: true` にします。通常は `/` から `/ja/` へ自動転送されますが、各記事の接頭辞なし URL も同時に用意されるわけではありません。

本文の同じ言語へのリンクには、`/ja/` や `/en/` を付けず、`/guides/getting-started/` のように書きます。Markdown のリンクと `button`・`card` は、現在の言語のページを探し、Hugo が決めた公開 URL を使います。同じ記述で、日本語を直下に公開する設定なら `/guides/getting-started/`、言語別のサブディレクトリ設定なら `/ja/guides/getting-started/` になります。`baseURL` に公開先のサブディレクトリがあれば、その配下に解決します。

Markdown のリンクに相対のパス（`../other/` や、記事に添えた `file.pdf`）を書いたときは、そのページの公開 URL から行き先を計算し、サイトの先頭からのパス（`/guides/other/`）で出力します。記事のページでの行き先は変わりません。本文が別のページに表示されたとき（要約を一覧やトップページに出すなど）も、同じ行き先になります。同じページの中の見出しへのリンク（`#見出し`）は、そのまま出力します。`button`・`card`・メニューの「/」で始まらないパスは、これまでどおり、サイトの先頭からのパスとして扱います。

## ビルドと検索インデックス

```bash
hugo --minify
```

検索インデックスは Hugo のビルド時に言語ごとの JSON（`search/<言語>.<ハッシュ>.json`）として生成されます。ビルド後に別のコマンドを実行する必要はなく、`hugo server` のプレビューでも検索できます。検索には同梱の [MiniSearch](https://github.com/lucaong/minisearch) 7.2.0 を使い、最初に検索ダイアログを開いたときにブラウザが MiniSearch とインデックスを読み込みます。外部サービスへの通信はありません。日本語などの単語の区切りがない文章は 2 文字ずつに分けて索引を作るため、語の途中からでも検索できます。

検索結果には記事の総件数と、各記事のタイトル・パス・抜粋を表示します。
さらに、検索語が見出しまたはその配下の本文に一致した箇所を、記事ごとに最大3件表示します。
記事タイトルから記事の先頭へ、見出しから該当箇所へ移動できます。見出しがタブや折りたたみの中にある場合は、その部分を開きます。ページを読み込み直したときは、見出しへは戻らず、見ていた位置のままです。
↑ / ↓ と Enter でも記事・見出しを選択できます。件数は「さらに読み込む」で表示する記事数や見出し数によらず、検索に一致した記事全体の数です。

## コンテンツ構成

```
content/
  _index.md                 # トップ（本文の Markdown とショートコードで構成）
  guides/
    _index.md               # セクション（title / params.icon / weight / description）。ヘッダのメニューに出る
    getting-started.md
    installation/
      index.md              # ページバンドル
      screenshot.png        # 画像はページと同じ場所に置く
  reference/
    _index.md
  about.md                  # 一番上に置いた記事。これも、ヘッダのメニューに出る
```

### Front Matter

```yaml
title: "ページタイトル"
weight: 10            # サイドバー・前後ナビの並び順
description: ""       # 一覧カード・OG・meta description
draft: true
params:
  icon: "terminal"    # 見出しとサイドバーのアイコン（未指定なら親から継承）
  badge: "new"        # サイドバーに付くラベル（任意）
```

`title`・`weight`・`description`・`draft` など Hugo の標準項目は直下に置きます。`icon`・`badge`・`lead`・`image`・`private`・`open` など Notey 独自のページ設定は、すべて `params` の中に置いてください。

## トップページ

`content/_index.md` の**本文**に、表示したい順番で Markdown とショートコードを書きます。カード・表・コード・画像も本文で編集でき、ブロックを移動・追加・削除すると、そのままページ構成に反映されます。実例は [exampleSite/content/_index.ja.md](exampleSite/content/_index.ja.md) を参照してください。

キャッチコピーなど、まとめて管理したい情報だけを `params.hero` に残せます。`hero` ショートコードは、省略した引数を `params.hero` から読みます。

````markdown
---
title: "Notey"
description: "技術文書をまとめるドキュメントサイト"
params:
  hero:
    eyebrow: "Notey · Documentation theme"
    title: "技術を記録し、*知識を育てる。*"
    lead: "導入から運用まで、必要な情報をひとつに。"
    image: "/favicon.png"
    imageAlt: "本を読むキャラクター"
---

{{< hero >}}
{{< actions >}}
{{< button href="/guides/getting-started/" primary=true arrow=true >}}はじめる{{< /button >}}
{{< button href="/reference/shortcodes/" >}}表示例を見る{{< /button >}}
{{< /actions >}}
{{< command >}}hugo server{{< /command >}}
{{< /hero >}}

{{< specs >}}
{{< spec value="ja / en" >}}多言語に対応{{< /spec >}}
{{< spec value="Light / Dark" >}}配色を切り替えて比較{{< /spec >}}
{{< /specs >}}

{{< section title="必要な情報を見つける" >}}
{{< card-grid variant="feature" >}}
{{< card title="全文検索" icon="search" href="/guides/search/" >}}
**MiniSearch** でドキュメント本文を検索できます。
{{< /card >}}
{{< card title="画像" icon="overview" href="/reference/images/" >}}
記事と画像を同じフォルダーで管理できます。
{{< /card >}}
{{< /card-grid >}}
{{< /section >}}

{{< section title="左右に内容を並べる" >}}
{{< columns layout="wide-right" align="center" >}}
{{< column >}}
### 編集してプレビュー

- [x] 本文は Markdown で記述
- [x] カードや図もショートコードで追加

| ファイル | 用途 |
| --- | --- |
| `_index.md` | トップページ |
{{< /column >}}
{{< column >}}
```bash
hugo server
```
{{< /column >}}
{{< /columns >}}
{{< /section >}}

{{< section title="ドキュメントを書き始めよう" variant="cta" >}}
まずはサンプルの記事を開いてみてください。

{{< actions >}}
{{< button href="/guides/getting-started/" primary=true >}}ガイドを読む{{< /button >}}
{{< /actions >}}
{{< /section >}}
````

`params.hero` は任意です。`{{< hero title="見出し" lead="説明" image="/favicon.png" >}}…{{< /hero >}}` のように本文側だけで指定することもできます。見出しを省略した `hero` はページタイトルを使います。本文に `hero` を置かなければ、ヒーローを自動追加しません。

`columns` の `layout` は `equal`（均等・自動段組み）、`wide-right`（右を広く）、`wide-left`（左を広く）。`wide-right` / `wide-left` は画面幅 900px 以下で1列になります。`align="center"` で列の内容を縦方向に中央揃えできます。各 `column` の本文には通常の Markdown や他のショートコードを書けます。`card` も Markdown と従来の HTML に対応します。

使用例は `{{< ... >}}` 記法です。この記法の内側の見出しは Hugo の自動目次には含まれないため、記事の目次に載せる見出しはショートコードの外に書いてください。ページへのリンクは `/guides/` のように言語の接頭辞を省略します。`/favicon.png` など静的ファイルのパスにも言語の接頭辞は不要です。どちらもサブディレクトリ公開時には `baseURL` の配下へ解決します。

ショートコード内で同じ見出しを繰り返しても、見出しリンクが別の場所へ飛ばないように重複する ID を調整します。リンク先を明示したい場合は、`## インストール {#install-linux}` のようにページ内で一意の ID を指定できます。

以前のメタデータ中心のトップページから移行する場合、`hero` の `title`・`eyebrow`・`lead`・`image`・`imageAlt` は `params.hero` に移します。`hero.buttons`・`hero.install` は `actions` / `button` / `command`、`specs` は `specs` / `spec`、`features` は `section` / `card-grid` / `card`、`showcase` は `columns` / `column` と Markdown、`cta` は `section variant="cta"` として本文に書き直してください。旧メタデータのブロックは自動描画しません。

## 1 ページをまるごと使う

トップページ以外でも、フロントマターに `layout: landing` を書くと、トップページと同じ作りのページになります。サイドバー・ページのタイトル・更新日・目次・前後のページへのリンクを表示せず、**本文だけ**を、画面の幅いっぱいに表示します。本文の上には、パンくず（いまいる場所と、上のページへのリンク）だけを表示します（トップページには、表示しません）。記事（`*.md`）にも、フォルダ（`_index.md`）にも書けます。手続きの入り口やサービスの一覧のように、カードを並べたページに向いています。実例は [exampleSite/content/reference/landing.ja.md](exampleSite/content/reference/landing.ja.md) を参照してください。

````markdown
---
title: "各種の手続き"
layout: landing
---

# 各種の手続き

目的に合った手続きを選んでください。

{{< section title="アカウントを作る・続ける" icon="user" variant="band" >}}
{{< card-grid >}}
{{< card title="新しく申し込む" icon="user-add" href="/guides/getting-started/" button="申し込みへ" >}}
アカウントを新しく作る

{{< badge "これから使う方" >}} {{< badge text="受付中" kind="new" >}}

[外部から使う場合](/guides/search/)
{{< /card >}}
{{< card title="年度末の継続" icon="calendar" href="/guides/search/" button="申し込みへ" >}}
次の年度も同じアカウントを使う

{{< badge "アカウントのある方" >}}
{{< /card >}}
{{< /card-grid >}}
{{< /section >}}

{{< section title="保存できる量を変える" icon="database" variant="band" more="/reference/storage/" moreText="上限を確かめる" >}}
{{< card-grid >}}
{{< card title="容量の変更" icon="database" href="/reference/storage/" button="申し込みへ" >}}
上限の範囲で容量を変える
{{< /card >}}
{{< /card-grid >}}
{{< /section >}}
````

- **タイトル**: レイアウトは、ページのタイトルを表示しません。本文に `# 各種の手続き` と書くか、`hero` を置きます。フロントマターの `title` は、ブラウザーのタブ・サイドバー・検索・前後のページへのリンクで使います。
- **フォルダ**: `_index.md` に書いたときも、中のページの一覧は、自動では表示しません。必要な行き先を、本文にカードで書きます。中のページは、今までどおりの表示です。
- **ほかのページへ**: サイドバーが無いので、ヘッダと、本文のリンクから移ります。画面の狭い端末では、メニューボタンで、サイトの一覧を開けます（トップページと同じ）。
- **`section` の見出しの行**: `variant="band"` は、見出しの行を色の付いた帯にして、節の間を詰めます。`icon` は見出しの前のアイコン、`more` は見出しの行の右に出すリンクの行き先、`moreText` はその文字です（省略すると「詳しく見る」）。`icon`・`more` は、帯にしない節でも使えます。`variant="cta"` の節では、表示しません。
- **`card` のボタン**: `button="申し込みへ"` と書くと、カードの右下に、ボタンを表示します。`href` と一緒に書きます（`href` が無いと、ビルドを止めて知らせます）。ボタンを書いたカードは、ボタンを押したときだけ、`href` の行き先へ進みます（カード全体は、リンクになりません。`button` を書かないカードは、今までどおり、カードのどこを押しても進みます）。本文に書いたリンクは、そのリンクの行き先へ進みます。カードの文の量が違っても、同じ行のカードのボタンは、下にそろいます。通常のカードでは、アイコンを、見出しと本文の左に大きく表示し、本文の `badge` を、サイトの色で、少し大きく表示します（`kind` を書いた `badge` は、その色のまま）。
- `section`・`card` の新しい引数は、`layout: landing` のページでなくても（サイドバーのあるページ・トップページでも）使えます。書かなければ、今までと同じ表示です。

`badge` を 1 行に並べるときは、`{{< badge "A" >}} {{< badge "B" >}}` のように、間に空白を入れて書けます。名前を付けない書き方（`"A"`）と、名前を付けた引数（`kind="new"`）は、1 つの `badge` の中で混ぜられません。色を変えるときは、`text="A" kind="new"` と書いてください（Hugo の決まり）。

## お知らせ

日付の順に並べる記事（お知らせ・更新情報など）を、一覧・カテゴリ・新着として表示できます。

「お知らせ」に限りません。技術メモ・手順書・リリースの記録など、新しい順に並べたい記事のフォルダなら、何にでも使えます。そのため、画面の文言は「お知らせ」と呼ばず、「記事」と呼びます。一覧へのリンクには、フォルダのタイトルが入ります（タイトルが「技術メモ」なら「「技術メモ」の一覧」「「技術メモ」の一覧へ戻る」）。設定は要りません。

使用例は `exampleSite/content/news/` にあります。[お知らせの書き方](exampleSite/content/news/notice/writing-news.ja.md) が、書き方の説明を兼ねたサンプルの記事です。

```
content/
  news/
    _index.md          # layout: news を指定する（お知らせのフォルダ）
    notice/
      _index.md        # カテゴリ。title がカテゴリ名、weight が並び順
      opened.md        # 記事
    release/
      _index.md
      v2/
        index.md       # ページバンドルでもよい
```

```yaml
# content/news/_index.md
title: "お知らせ"
layout: news
description: "更新やメンテナンスの情報です。"
```

- **一覧**: `_index.md` に `layout: news` を指定したフォルダは、配下の記事を新しい順に、年ごとの見出しを付けて 20 件ずつ表示します。2 ページ目以降は `/news/page/2/` です。一覧のページに、右側の目次は表示しません。
- **カテゴリ**: 直下のフォルダがカテゴリです。一覧に、カテゴリごとのタブと件数が付きます。カテゴリのフォルダに設定は要りません。同じ形の一覧を、そのカテゴリの記事だけで表示します。多言語のサイトでは、`_index.en.md` の `title` がその言語でのカテゴリ名になり、一覧にはその言語の記事だけが並びます。カテゴリのフォルダに入れずに置いた記事は、カテゴリなしで「すべて」に表示します。
- **記事**: 題の上に「NEW」・カテゴリ・日付を、本文の下に前後の記事（日付の順）と、一覧へ戻るリンク（「<フォルダのタイトル>」の一覧へ戻る）を表示します。
- **サイドバー**: お知らせのフォルダでは、記事を並べず、カテゴリと件数だけを表示します。
- **日付**: どの言語でも `2026.12.09 Wed` の形で表示します。並び順と表示には、記事の `date` を使います。
- **NEW**: 記事の `date` から 30 日のあいだ表示します。ページを開いたときにブラウザーが判定するので、サイトを組み立て直さなくても、期限を過ぎれば消えます。

| キー | 既定 | 説明 |
|:--|:--|:--|
| `params.news.newDays` | `30` | 「NEW」を表示する日数。`0` にすると表示しない |
| `params.news.newBy` | `date` | `lastmod` にすると、公開日ではなく更新日から数える |

`newBy: lastmod` は、更新日を Git の履歴から取るサイト（`enableGitInfo: true`）では、ビルドする環境が履歴をすべて取得している必要があります。履歴を 1 件だけ取得してビルドすると、すべての記事の更新日が最新のコミットの日になり、すべての記事に「NEW」が付きます。

### 新着をトップページに表示する

```markdown
{{< news section="/news" >}}
```

いちばん新しい記事を大きい枠に、その次の 3 件を右に並べ、一覧へのリンクを添えます。`count` で右に並べる件数、`title` で見出し（既定は「新着情報」）を変えられます。

大きい枠に表示する文章は、次の順で決まります。

1. 記事の本文の `<!--more-->` より上。ショートコードも表示します。
2. `<!--more-->` が無ければ、記事の `description`。
3. どちらも無ければ、本文の最初の段落（長いときは 3 行で省略）。

`<!--more-->` は、空白を入れずにこのとおり書きます（`<!-- more -->` は区切りになりません）。区切りになるのは、記事の中で最初に出てきた `<!--more-->` です。Hugo は、コード（`` ` `` で囲んだ中）に書いたものも区切りとして扱うので、区切りを使わない記事の本文には、この文字を書かないでください。

```markdown
---
title: "ドキュメントを公開しました"
date: 2026-12-09T10:00:00+09:00
---
導入から運用までの手順をまとめました。

{{< card title="まずはここから" icon="star" >}}
{{< actions >}}
{{< button href="/guides/getting-started/" >}}はじめる{{< /button >}}
{{< /actions >}}
{{< /card >}}

<!--more-->

ここから下は、記事のページにだけ表示します。
```

`<!--more-->` より上に書いた `card`・ノートの箱（`> [!NOTE]` など）・`button` は、大きい枠の中では、枠の色に合わせた見た目（半透明の枠・明るいボタン）に変わります。記事のページでは、ふつうの見た目です。

## よくある質問（FAQ）

質問ごとに記事を 1 つ書くと、フォルダのページに、質問と短い答えの一覧として表示できます。詳しい説明は、その記事のページに書きます。

```
content/faq/
├── _index.md            # layout: faq を指定する
├── login/               # 直下のフォルダ = 質問の種類
│   ├── _index.md        # title: ログイン
│   └── password.md      # 質問 1 つ = 記事 1 つ
└── apply/
    ├── _index.md
    └── deadline.md
```

```yaml
# content/faq/_index.md
---
title: "よくある質問"
layout: faq
---
```

```markdown
---
title: "パスワードを忘れました"
---
ログイン画面の「パスワードを忘れた方」から、再設定できます。

<!--more-->

ここから下は、記事のページにだけ表示します。
```

- **質問**: 記事の `title` です。
- **短い答え**: 本文の `<!--more-->` より上を、一覧に表示します。ショートコードも表示します。`<!--more-->` が無ければ記事の `description`、どちらも無ければ本文の最初の段落です（「お知らせ」の新着と同じ決まりです）。
- **詳しく見る**: 続きのある記事にだけ、その記事のページへのリンクを表示します。短い答えだけの質問には、表示しません。
- **種類**: 直下のフォルダが、質問の種類です。一覧に、種類ごとの見出しと、そこへ移るボタン（件数つき）が付きます。種類のフォルダに設定は要りません。種類のフォルダのページは、その種類の質問だけを表示します。
- **並び順**: 日付ではなく、`weight` の順（サイドバーの順）です。ページ送りはありません。全部の質問を 1 ページに表示します。
- **記事のページ**: ふつうのページです。下に、一覧へ戻るリンク（「<フォルダのタイトル>」の一覧へ戻る）を表示します。
- **サイドバー**: FAQ のフォルダでは、質問を並べず、種類と件数だけを表示します。
- 一覧の質問には、`#login-password`（種類のフォルダ名-記事のファイル名）の形でリンクできます。

サンプルは `exampleSite/content/faq/` にあります（質問 4 つ・種類 2 つ）。

## タイムライン

障害の対応状況や、作業の進み具合のような「経過」を、時刻つきで並べて表示します。`timeline` の中に、1 件ごとに `event` を書きます。

```markdown
{{< timeline >}}
{{< event time="10:52" status="発生" >}}
共有フォルダで、ファイルの書き込みが遅くなっています。
{{< /event >}}
{{< event time="11:10" status="調査中" >}}
原因を調査しています。
{{< /event >}}
{{< event time="12:40" status="復旧" >}}
復旧しました。通常どおり利用できます。
{{< /event >}}
{{< /timeline >}}
```

- **並び順**: 時刻（`time`）の新しいものが、上に並びます。新しい経過は、下に書き足しても、上に書き足しても、同じ表示になります。
- **最新**: いちばん新しい 1 件を、「最新」として大きく表示します。それより前の経過は、「これまでの経過（○ 件）を表示」のボタンの中にたたみます（JavaScript は使いません）。`{{< timeline open=true >}}` と書くと、たたまずに全部を表示します。
- **時刻の書き方**: `time` は、`11:50`・`12/25 11:50`・`2026-12-25 11:50`・`2026-12-25T02:50:00Z` など、好きな書き方で書けます。並べ替えは、日付として読むのではなく、`time` の中の数字を、左から順に比べます。そのため、同じ `timeline` の中では、時刻を同じ書き方にそろえてください。
  - 書き方がそろっていないとき（`11:50` と `12/25 11:50` が混ざっている・`time` の無い `event` がある）は、並べ替えずに、書いた順のまま表示し、Hugo が警告を出します。
  - 年を書かずに年をまたぐとき（`12/31 23:50` と `1/1 0:10`）と、午前・午後で書くときは、正しく並びません。年から書くか、`{{< timeline sort=false >}}` で並べ替えを止めて、新しいものを上に書いてください。
  - 同じ時刻の `event` は、新しい側に書いたほうを、上に表示します。
- **状態と色**: `status` は、状態を表す短い言葉です（色つきの札になります）。色は、`kind` で決めます。色は、ノートの箱（`> [!NOTE]` など）と同じ 4 つです。`kind` を省くと、`status` の言葉から決めます。

  | `kind` | 色 | `kind` を省いたときに、この色になる `status` |
  |---|---|---|
  | `danger` | 赤系 | 発生・障害・停止・中断（outage・incident・down） |
  | `warning` | 橙系 | 調査中・対応中・作業中・監視中・一部復旧（investigating・identified・in progress・monitoring） |
  | `tips` | 緑系 | 復旧・解決・完了・再開（resolved・restored・done・completed） |
  | `info` | 青系 | お知らせ・予定・開始・更新（notice・scheduled・started・update） |
  | （なし） | 灰色 | それ以外の言葉・`status` を書かないとき |

  ```markdown
  {{< event time="11:50" status="切り分け中" kind="warning" >}}
  原因を特定しました。
  {{< /event >}}
  ```

- **本文**: `event` の本文は Markdown です。コード・箇条書き・ノートの箱（`> [!NOTE]` など）・ほかのショートコードも書けます。`timeline` の中の、`event` の外に書いた文字は、表示しません。
- `event` を `timeline` の外に書くと、その 1 件だけを表示します（「最新」は付きません）。

サンプルは `exampleSite/content/status/` にあります。障害とメンテナンスの情報を、新しい順の一覧（`layout: news`。直下のフォルダが分類）にして、記事の中の経過を、タイムラインで書いています。

## 画像の生成ファイル名

本文画像を縮小・WebP 化するときは、加工用のコピーを `img/<画像内容から作った32桁のID>.<拡張子>` に置いてから処理します。公開する加工画像と Hugo の画像キャッシュが、元の長いファイル名や深いフォルダー階層を引き継がないようにしています。同名でも画像内容が違えば別の生成名になり、同一内容の画像は加工結果を共有できます。元画像・Markdown の参照・ライトボックスで開く原寸画像は変更しません。

自動生成する OGP 画像も、ページ URL から作った固定長 ID を使う `og/<32桁のID>.png` に保存します。ページ階層や URL が長くても、生成名の長さは変わりません。

この対策は Notey が作る加工画像のパスを短くするものです。元画像の配置先や HuPongo の作業フォルダー全体の長さまでは変更しません。すでに生成された古いファイルも自動では改名されません。テーマ更新後にサイトを再ビルドし、不要になった Hugo の画像キャッシュは通常のビルドに `--gc` を付けて整理できます（[Hugo の画像キャッシュ整理](https://gohugo.io/content-management/image-processing/#garbage-collection)）。

## コードの行へリンクする

Hugo の `anchorlinenos=true` と `lineanchors` を指定すると、行番号をクリックしてその行へリンクできます。Notey は URL のリンク先になっている行を背景色と左端のラインで強調します。行番号の `table` / `inline` 表示、ライト／ダーク表示に対応しています。

````markdown
```text {linenos=table anchorlinenos=true lineanchors="sample-"}
First line
Second line
Third line
```

[3行目へ](#sample--3)
````

`lineanchors` の値には Hugo が `-行番号` を付けるため、この例のリンク先は `#sample--3` です。コードブロックごとに異なる `lineanchors` を指定してください。別の行へ移動すると強調が切り替わり、通常の見出しへ移動すると解除されます。タブや折りたたみの中にある行へも移動できます。常に強調しておきたい行には、従来どおり Hugo の `hl_lines` を使えます。

## Mermaid と数式

どちらも標準設定では CDN を使いません。図や数式のために npm を実行する必要もありません。本文用の Google Fonts も無効にして完全にローカルで表示する場合は、`params.fonts.google: false` にします。

### Mermaid

`mermaid` のコードフェンスに図を書きます。Mermaid **12.4.1** と、各種の図・レイアウトに必要な ESM ファイルを同梱しています。図があるページだけ読み込み、ライト／ダーク切替に合わせて描画し直します。

````markdown
```mermaid
flowchart LR
  A[Markdown] --> B[Hugo]
  B --> C[Webサイト]
```
````

既存の図の見た目を保つため、レイアウトは `dagre`、描画スタイルは `classic` を既定にしています。図内の設定で `layout: elk` などを選ぶこともできます。図内の数式ラベルにはブラウザーの MathML 表示を使います。外部の画像・アイコン集などを指定する場合は、その素材も別途ローカルに用意してください。

`params.mermaid.url` は引き続き使用できます。指定すると同梱版に代わってその ESM URL を読み込みます。`/vendor/...` のようなサイト内パスは `baseURL` のサブディレクトリに対応します。CDN の URL を指定した場合はネット接続が必要になります。

### 数式

単独の数式は、追加設定なしで `math` のコードフェンスに書けます。

````markdown
```math
x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}
```
````

本文中の `\(...\)`、独立した数式の `$$...$$` と `\[...\]` も使用できます。その場合は、サイトの `hugo.yaml` に次の設定を追加します。`exampleSite/hugo.yaml` には設定済みです。

```yaml
markup:
  goldmark:
    extensions:
      passthrough:
        enable: true
        delimiters:
          inline: [['\(', '\)']]
          block: [['$$', '$$'], ['\[', '\]']]
```

```markdown
本文中の数式は \(\sqrt{x^2 + y^2}\) のように書きます。

$$
\int_0^1 x^2\,dx = \frac{1}{3}
$$
```

通貨やシェルの記法と衝突しないよう、単独の `$...$` は既定の区切り文字にしません。通常のコードフェンス・インラインコード内の記法は数式に変換しません。長い数式は本文の幅に収め、その枠内で横スクロールできます。

Hugo の `transform.ToMath` で HTML と MathML を生成するため、閲覧時の JavaScript は不要です。KaTeX **0.18.4** の CSS・フォントを同梱し、Hugo **0.173.0** の内蔵版に合わせています。Hugo の内蔵 KaTeX が更新された場合は、同梱の CSS・フォントとの互換性も確認してください。不正な式はビルド警告とページ内のエラー表示になり、元の入力は残ります。

使用例は [数式のサンプル記事](exampleSite/content/reference/math.ja.md)、配布物の出典・ライセンスは [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を参照してください。同梱版は固定しているため、ライブラリの更新はテーマの更新として行います。

## 注意書き（GitHub 式のアラート）

Markdown の引用で書く GitHub 式のアラートを、色つきの箱（ノート）で表示します（`layouts/_markup/render-blockquote.html`。Hugo 0.132 以降）。ショートコードではないので、ほかのテーマや GitHub でも、そのまま読めます。

```markdown
> [!WARNING]
> 操作の前に確認してください。

> [!TIP] 見出しを変える
> `[!TIP]` の後ろに書いた文字が見出しになります。
```

| 書き方 | 色 | 見出しの初期値（i18n） |
|---|---|---|
| `[!NOTE]` | 青系 | `ui.note` |
| `[!TIP]` | 緑系 | `ui.tip` |
| `[!IMPORTANT]` | 青系 | `ui.important` |
| `[!WARNING]` | 橙系 | `ui.warning` |
| `[!CAUTION]` | 赤系 | `ui.danger` |

- 箱の中の行は、すべて `> ` で始めます。段落を分けるときは、`>` だけの行を挟みます。
- コード・箇条書き・`icon` のような文中のショートコードは、中に書けます（どの行も `> ` で始めます）。
- `steps`・`card` のように、中身を囲むショートコードは、箱の中には書けません（中身が、引用として表示されます）。
- ふつうの引用（`> 文`）はそのまま `<blockquote>` です。
- `info` `tips` `warning` `danger` ショートコードは、外しました（2026-12）。`{{< info >}}` と書いてあるページは、Hugo がエラーで止まります。次のように書き換えてください（`title="…"` は、`[!NOTE]` の後ろに書きます）。

  | 外したショートコード | 書き換え |
  |---|---|
  | `{{< info >}}` | `> [!NOTE]` |
  | `{{< tips >}}` | `> [!TIP]` |
  | `{{< warning >}}` | `> [!WARNING]` |
  | `{{< danger >}}` | `> [!CAUTION]` |

  ```markdown
  {{< warning title="変更する前に確認" >}}
  設定を変えると、すぐに反映されます。
  {{< /warning >}}
  ```

  ```markdown
  > [!WARNING] 変更する前に確認
  > 設定を変えると、すぐに反映されます。
  ```

## チェックリスト

Markdown の標準の書き方（`- [x]` と `- [ ]`）を、チェックリストとして表示します。ショートコードは要りません。

```markdown
- [x] 終わったこと（緑のチェック）
- [ ] まだのこと（空の丸）
```

- 表示だけです。ページの上で押して、付け外しすることはできません。
- 入れ子、番号付きの箇条書き（`1. [x]`）、カードやノートの箱（`> [!NOTE]` など）の中でも使えます。
- `checklist` ショートコードは、外しました（2026-12）。`{{< checklist >}}` と書いてあるページは、Hugo がエラーで止まります。囲みの 2 行を消して、各項目を `- [x] …` に書き換えてください。

## 主な params

| キー | 既定 | 説明 |
|:--|:--|:--|
| `params.tagline` | – | ホームの HTML タイトルに添える短い説明 |
| `params.character` | `/favicon.png` | hero の image とページの params.hero.image を省略したときの画像 |
| `params.logo` | `favicon` | ヘッダのロゴ画像 |
| `params.editURL` | – | 「このページを編集」のベース URL |
| `params.showEditLink` | `true` | 編集リンクの表示。`editURL` と記事ファイルがある場合のみ表示し、ページの `params` で上書き可能 |
| `params.images.maxWidth` | `1440` | 本文画像のリサイズ上限 |
| `params.versions` | – | `[{name, url, current, label}]` |
| `params.showVersion` | `true` | サイト全体のバージョン選択とサイト名横のバージョン表示。`versions` がある場合のみ表示 |
| `params.showLogin` | `false` | ヘッダの「Login」「Logout」と、ログイン後の検索。Hugo の役割（roles）で版を分けたサイトだけで使う |
| `params.logoutURL` | – | 「Logout」のリンク先（例 `/oauth2/sign_out`）。空なら「Logout」は表示しない |
| `params.og.default` | – | 既定の OG 画像 |
| `params.og.font` | `fonts/og.ttf` | OG 自動生成に使う TTF（assets 配下） |
| `params.fonts.google` | `true` | Google Fonts（Noto Sans JP / M PLUS Rounded 1c / Source Code Pro）の読み込み |
| `params.mermaid.url` | 同梱の Mermaid 12.4.1 | 別の Mermaid ESM URL を使う場合に指定 |
| `params.news.newDays` | `30` | お知らせの「NEW」を表示する日数。`0` で表示しない（「お知らせ」を参照） |
| `params.news.newBy` | `date` | 「NEW」を数え始める日。`date`（公開日）または `lastmod`（更新日） |
| `params.storage.prefix` | `/storage` | サイトの外に置いた大きなファイルへのパスの頭。本文には `[data.bin](/storage/public/data.bin)` のように、ホスト名なしで書く |
| `params.storage.base` | – | そのファイルを配る場所の頭（例 `https://files.example.com`）。空ならサイトと同じホスト。環境ごとに `HUGO_PARAMS_STORAGE_BASE` で渡せる |

`params.storage` は、大きなファイル（Git に入れられないもの）をサイトの外に置くときに使います。本文のリンク・画像・`video` などのパスが `params.storage.prefix` で始まるとき、`params.storage.base` があればその前に付けます（`/storage/a.bin` → `https://files.example.com/storage/a.bin`）。`base` が空なら、ほかのサイト内パスと同じく `baseURL` の配下に解決するので、ファイルをサイトと同じ場所に置いて配れます。テスト環境と本番で置き場が違うときは、本文を変えずに、ビルドのときの環境変数 `HUGO_PARAMS_STORAGE_BASE` だけを変えます。

OG 画像は、ページの `params.image`、ページバンドル内の `cover`・`og`・`thumbnail` 画像、自動生成画像、`params.og.default` の順に選びます。自動生成には `assets/og/base.png` と `assets/fonts/og.ttf`（または `params.og.font` の指定先）の両方が必要です。サンプルの既定画像は同梱の `/favicon.png` を使っています。`/images/share.png` のようなサイト内パスは `baseURL` の配下に解決されます。

### カテゴリーナビゲーション

サイトの一番上にあるものを、ヘッダのメニューに自動で表示します。`content/guides/` や `content/reference/` のようなフォルダ（最上位のセクション）と、`content/about.md` のような、一番上に置いた記事の両方です。設定は不要です。表示名は、フォルダは `_index.md` の、記事はその記事の `linkTitle`（省略時は `title`）、並び順は `weight` で指定できます（フォルダと記事を、まとめて `weight` の順に並べます）。左サイドバーには、選択中のセクションの記事一覧を表示します。

一番上に置いた記事（`content/about.md` など）には、左サイドバーと、前後のページへのリンクを表示しません。フォルダに入っていない記事なので、左に並べるものが、ヘッダのメニューと同じになるためです。本文は、ページの真ん中に表示します（右の目次は、今までどおりです）。画面の狭い端末のドロワーにも、ヘッダのメニューの分だけを表示します。

メニューに出したくないフォルダ・記事には、フロントマターに `params.navigation.main: false` を書きます。

```yaml
---
title: このサイトについて
params:
  navigation:
    main: false
---
```

| フロントマター | 動作 |
| --- | --- |
| 書かない | 一番上にあるフォルダ・記事は、メニューに出る |
| `params.navigation.main: false` | そのフォルダ・記事を、メニューから外す（ページそのものは、今までどおり公開されます。フォルダの中のページも、サイドバーも、そのままです。一番上に置いた記事を外すと、どの一覧にも出なくなるので、本文のリンクか検索から開きます） |
| `params.navigation.main: true` | 書かなくても同じ動きなので、指定は不要です（書いてあっても問題ありません） |

- メニューに並ぶのは、サイトの一番上にあるものだけです。フォルダの中の記事は、そのフォルダを開いたときの、左サイドバーに出ます。
- `params.navigation.main` に書けるのは、`true`・`false` です。入れ子の形（`main:` の下に項目を書く形）は、`true` と同じに扱い、中の項目は読みません。それ以外の値（文字で書いた `"false"` など）は、ビルドをエラーで止めます（「メニューに出す」と取り違えないように）。
- 一番上の記事を、Hugo 標準の `menus.main`（下の「バージョン表示とヘッダのリンク」）に入れたときは、その記事は `menus.main` の位置に 1 回だけ出ます。
- 0.23 までは、メニューに出るのは、一番上のフォルダだけでした。一番上に置いた記事は、`menus.main` に足さない限り、どのメニューにも出ませんでした。また、一番上に置いた記事にも、左サイドバー（サイトの一番上にあるフォルダと記事の一覧）と、前後のページへのリンクを表示していました。

カテゴリが横幅に収まらない場合は、メニュー上でマウスホイールを回すと横にスクロールします。トラックパッドの横スクロールと Tab キーでの移動にも対応します（Tab キーで移った項目が、端で切れているときは、全体が見える位置まで動かします）。画面幅が 860px 以下の場合は、右上のメニューボタンから左側のドロワーを開き、カテゴリ・記事一覧・言語・テーマなどを操作できます。

### バージョン表示とヘッダのリンク

バージョン表示が不要な場合は、サイトの `hugo.yaml` に以下を指定します。`exampleSite` は非表示にしています。

```yaml
params:
  showVersion: false
```

PC・モバイルのバージョン選択と、サイト名横のバージョン表示をまとめて切り替えます。サイト全体の設定で、記事ごとの上書きはありません。
`params.versions` は残しておけるので、必要になったときに `showVersion: true` にすれば再表示できます。フラグを省略した既存サイトでは、これまでどおり `versions` の設定に従います。

ヘッダの外部リンクは `menus.main` で追加する任意のメニューです。以前の `exampleSite` にあった GitHub リンクは削除しました。
既存サイトにそのリンクが残っている場合は、`hugo.yaml` の `menus.main` から該当する GitHub の項目を削除してください。ほかにメニューがなければ `menus.main` 自体も省略できます。

### ログイン・ログアウトの表示

Notey はログインのいらないサイトのためのテーマなので、初期値では「Login」も「Logout」も表示しません。
一部のページをログインした人だけに見せるサイトでは、`hugo.yaml` に以下を指定します。

```yaml
params:
  showLogin: true
  logoutURL: "/oauth2/sign_out"   # 省略すると「Logout」は表示しません
```

この設定は、Hugo 0.153 以上の役割（`roles` と `sites.matrix`）で、サイトを「ログインしていない人の版」（例: `/…`）と
「全ページ入りの版」（例: `/member/…`。`roles` で先に並べた役割）に分けているときだけ働きます。役割が 1 つのサイトでは、
`showLogin: true` にしても何も表示しません。ログインそのものは、Web サーバー（Nginx と oauth2-proxy など）が
全ページ入りの版の場所（`/member/`）に対して求めます。Notey は、ログインの画面の URL を知る必要がありません。

| 開いているページ | ヘッダ |
|:--|:--|
| ログインしていない人の版 | 「Login」。同じページの全ページ入りの版へのリンク |
| 全ページ入りの版 | 「Logout」。`logoutURL` へのリンク |

画面の幅が狭く、メニューをボタンに畳んでいるときも、「Login」「Logout」はヘッダに表示します
（言語・バージョン・テーマの切り替えは、メニューの中に移ります）。

文言は、どの言語でも「Login」「Logout」です（`i18n` の `ui.login`・`ui.logout`）。変えたいときは、サイトの
`i18n/<言語>.yaml` に同じキーを書きます。

どちらを表示するかは、サイトを組み立てたときに決まります。ログインした人が、ブックマークなどからログインしていない人の版の
ページを開いたときは、同じページの全ページ入りの版へ自動で移ります。そのあいだ「Login」は表示しません。
ログインしているかどうかは、全ページ入りの版を開いたことのあるブラウザだけが、その版の小さなファイル
（`/member/search/index.<言語>.json`）を取りに行って確かめます。初めて来た人のページからは、この通信をしません。

検索の索引は、`showLogin` に関係なく、役割ごとにその版の場所（`/member/search/`）に出します。ログインした人向けのページの
題と本文が、Web サーバーが守っていない場所に出ないようにするためです。`showLogin: true` のときは、ログインした人が
ログインしていない人の版のページから検索しても、全ページが見つかります。

役割をほかの目的で使っているサイトでは、`showLogin` を指定しないでください。

### 「このページを編集」の表示

HuPongo などでローカル編集して Git に push する場合は、サイトの `hugo.yaml` で非表示にできます。`exampleSite` はこの設定にしています。

```yaml
params:
  showEditLink: false
```

Web 上のエディターへのリンクが必要な場合は、`showEditLink: true` と `editURL` を指定してください。
`editURL` を省略・空文字にした場合もリンクは表示しません。既存サイトで `showEditLink` を指定しない場合は、これまでどおり `editURL` の設定に従います。

ページごとに切り替える場合は、記事の front matter の `params.showEditLink` を指定します。ページの設定がサイト全体の設定より優先されます。

```yaml
title: "編集リンクを表示しない記事"
params:
  showEditLink: false
```

GitHub 専用の機能ではなく、指定した `editURL` にコンテンツディレクトリからのファイルパス（例: `guides/start.ja.md`）を付けて、各サービスの Web エディターを開くリンクです。
以下は `main` ブランチの `content/` に記事を置く場合の例です。ホスト名、所有者、リポジトリ名、ブランチ、コンテンツの場所を実際の構成に合わせて変更してください。

| サービス | `params.editURL` の例 |
|:--|:--|
| GitHub | `https://github.com/OWNER/REPO/edit/main/content/` |
| Forgejo | `https://forgejo.example.com/OWNER/REPO/_edit/main/content/` |
| Gitea | `https://gitea.example.com/OWNER/REPO/_edit/main/content/` |
| GitLab | `https://gitlab.com/OWNER/REPO/-/edit/main/content/` |

ログインや編集権限、変更の保存方法はリンク先サービスが扱います。テーマが Git の push を実行する機能ではありません。

## HuPongo のショートコード補完

`layouts/_shortcodes/` の全20種類に、説明・引数の案内、使用例、挿入用ひな形、実際の表示を撮影したプレビュー画像を同梱しています。

- 対象: `actions`、`badge`、`button`、`card`、`card-grid`、`column`、`columns`、`command`、`event`、`hero`、`icon`、`news`、`num`、`section`、`spec`、`specs`、`steps`、`tab`、`timeline`、`video`
- `<名前>.html` の先頭 Hugo コメント: 説明と `@param` による引数の案内。
- `hupongo/shortcodes/<名前>.yaml`: `schema_version: 1`、詳細に表示する `usage`、選択時に挿入する `snippet`。
- `hupongo/shortcodes/<名前>.preview.png`: 同じ使用例を Notey の CSS・JavaScript・Material Symbols アイコンフォントで描画した、ライト配色の見本。

HuPongo の本文で `{{<` を入力し、候補の詳細を開くと確認できます。`card-grid`・`columns`・`specs`・`tab`・`timeline` のひな形は、子要素を含みます。`spec` の候補には親の `specs` も含めています。`column` は `columns` の内側に、`event` は `timeline` の内側に挿入してください。`card` と `column` の本文には Markdown を使えます。既存の `card` や `columns` に書いた `<p>`・`<div>` などの HTML も引き続き利用できます。

`video` の `/media/demo.webm` と `/media/demo-poster.png` は置き換え用の見本パスです。動画ファイルは同梱していないので、実際の動画・画像を `static/media/` などに配置してパスを変更してください。プレビュー画像のデモ映像は説明用に作成したものです。

説明用ファイルは Hugo のテンプレート領域の外にまとめており、除外用の `module.mounts` 設定は不要です。専用フォルダーに対応した HuPongo を利用してください。旧版の HuPongo では使用例・画像が出ない場合がありますが、通常の Hugo ビルドに影響はありません。

画像は本文領域だけを撮影した静的な見本です。文字の折り返しやフォントは閲覧環境で変わります。タブの操作や動画の再生は、実ページのプレビューで確認してください。

テンプレートを改修するときは、説明と引数を `layouts/_shortcodes/`、表示部分を `layouts/_partials/shortcodes/blocks/` で編集します。共通の `render.html` / `emit.html` は、入れ子の子要素を再変換せず、親の Markdown だけを描画するための処理です。開始・終了タグを持つショートコードでは、入口の `.InnerDeindent` 参照も残してください。Hugo が終了タグの有無を判定するために使用します。

本文を表示するテンプレートを上書きする場合は、`.Content` の代わりに `{{ partial "render-content.html" . }}` を使ってください。ページ全体でショートコード内の見出し ID を確定し、対応する見出しリンクも調整します。

## HuPongo のレイアウトの名前

HuPongo の「ページの設定」→「表示・一覧」の「レイアウト」に出す名前と説明を、同梱しています。

- 対象: `news`（新しい順の一覧（お知らせ・記事）。`layouts/news.section.html`）、`faq`（よくある質問（FAQ）。`layouts/faq.section.html`）、`landing`（1 ページをまるごと使う（サイドバー・目次なし）。`layouts/landing.html`。記事にもフォルダにも出ます）
- `hupongo/layouts/<名前>.yaml`: `schema_version: 1`、画面に出す名前の `label`、マウスを載せたときに出す 1 行の説明の `description`。

`<名前>` は、フロントマターの `layout` に書く名前（レイアウトのファイル名の、最初の「.」より前）です。ファイルを置いていないレイアウトは、HuPongo では、ファイル名のまま表示されます。ショートコードの説明用ファイルと同じく、Hugo のテンプレート領域の外にあるので、通常の Hugo ビルドには影響しません。

## HuPongo に出す字の訳（英語）

HuPongo の画面を英語にしたときに出す、ショートコードとレイアウトの説明の英語を、同梱しています。

- `hupongo/i18n/en.yaml`: `schema_version: 1`、`layouts.<名前>` に `label`・`description`、`shortcodes.<名前>` に `description`・`params.<引数の名前>`・`usage`・`snippet`。
- HuPongo は、画面の言語が英語のとき、このファイルに書いてある項目を、項目ごとに、もとの字（`<名前>.html` の先頭のコメント、`hupongo/shortcodes/<名前>.yaml`、`hupongo/layouts/<名前>.yaml`）の代わりに表示します。書いていない項目は、もとの字のまま表示します。
- 見本の画像（`<名前>.preview.png`）は、言語で分けていません。
- 説明は、文の頭を大文字で書きます（`equal makes …. With wide-right …` のように、2 文めを、小文字の名前で始めない）。HuPongo は、マウスを乗せたときの説明を、最初の 1 文で切ります（英語は、「. 」のあとが大文字の所）。

ショートコード・引数・レイアウトを足したとき、説明を変えたときは、このファイルも直してください。このファイルに対応していない HuPongo は、もとの字を表示します。Hugo は、このフォルダーを読みません（サイトの組み立てには、影響しません）。

## v1（旧 Notey）からの移行

- ショートコード名は互換です（`card` `card-grid` `tab` `num` `icon`）。`tab` の `active` 指定もそのまま使えます。
- `info` `tips` `warning` `danger` ショートコードは、外しました（2026-12）。「注意書き（GitHub 式のアラート）」の書き方に書き換えてください。
- 検索は Fuse.js + `search.json` から MiniSearch（Hugo が生成するインデックス）に置き換わりました。`outputs.home` の `JSON` と `outputFormats.JSON` の設定は削除できます。
- `page.word.html`（Word 出力）と `outputs.page: [HTML, word]` は同梱していません。必要なら v1 の該当ファイルを `layouts/` に戻してください。
- 見出し ID を使うため `autoHeadingID: false` は外してください。
- アイコンの名前・コードポイントと `icomoon.woff` のファイル名は互換性のため維持しています。48 個すべての図形を Google 公式の Material Symbols Rounded に置き換えたため、以前と形状が変わるものがあります。`proxmox`・`tux`（`linux`）・`docker`・`windows` は配布対象に含みません。

## ライセンス

テーマ本体は [MIT](LICENSE) です。アイコンの元 SVG と、それらから生成したフォントには [Apache License 2.0](LICENSES/Apache-2.0.txt) が適用されます。アイコンは 62 個です。旧 Notey から引き継いだ 48 個は、すべてを Google 公式の Material Symbols Rounded から取得し直し、出典が未確定だった旧フォントの図形は使用していません。2026-12 に追加した 14 個（`database-search`・`database-add`・`database-off`、`user`（`person`・`people`）とその `-add`・`-search`・`-edit`・`-check`・`-remove`（`-delete`）、`lock`（`password`）、`group` とその `-add`・`-remove`（`-delete`）・`-search`）も、同じ取得元の同じコミットから取得しています。

各ページのフッターと検索画面の「ライセンス・クレジット」から、共通のダイアログを開けます。最初は Notey、Material Symbols、Mermaid、KaTeX、MiniSearch の名前・用途・ライセンスをコンパクトに表示し、各項目の「詳細」から説明・ライセンス原文・出典を確認できます。依存ライブラリの一覧は詳細内で展開できます。開き直すと一覧表示に戻ります。日英表示・モバイル・ダークモードに対応し、検索中に開いた場合も検索内容を保持します。Esc、閉じるボタン、背景のクリックで閉じられます。

クレジット本文は各記事の HTML に埋め込まず、ダイアログを初めて開くときに同じサイトの共通ファイルから読み込みます。同じページ内では読み込み済みの内容を再利用し、失敗した場合は「再試行」できます。Hugo が言語ごとに `credits/<言語>.min.<ハッシュ>.html` を生成するため、追加設定や外部サービスは不要です。公開時は、この `credits/` ディレクトリも含めて生成サイト全体を配置してください。本文は `layouts/_partials/credits-content.html`、ダイアログの枠は `layouts/_partials/credits.html` で管理しています。クレジット本文は記事ではないため、検索の対象になりません。

同梱の Mermaid・KaTeX・MiniSearch とその依存ライブラリ・フォントには、それぞれのライセンスが適用されます。詳細は [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) と `static/vendor/` 内のライセンス・出典ファイルを参照してください。生成サイトにもコピーされるこれらのファイルは、アプリやサイトを再配布する際も保持してください。

検索に使う MiniSearch は [MIT ライセンス](LICENSES/MiniSearch-MIT.txt) です。変更していない公式の ES モジュールを `static/vendor/minisearch/7.2.0/` に、ライセンス原文・出典とともに収録しています。

取得元のコミット、アイコンごとの URL・SHA-256・名前の対応は [manifest.json](icons/material-symbols/manifest.json)、加工内容と配布時の扱いは [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) に記録しています。`icomoon` という名前は既存の CSS とファイル名の互換性のために残しており、現在のフォント生成には FontTools を使用します。

Apache 2.0 の条件を守ることで、有料アプリへの同梱も可能です。`static/fonts/NOTICE.txt` と `static/fonts/LICENSES/` は Hugo の出力にもコピーされます。テーマ、テーマを同梱するアプリ、フォントを含む生成サイトを配布する際は、対応するライセンス原文・著作権表示・加工の記録を保持してください。
