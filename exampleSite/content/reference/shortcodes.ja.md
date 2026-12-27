---
draft: false
title: "ショートコード"
weight: 10
description: "ノート・タブ・タイムライン・カード・折り畳み"
params:
  icon: "code"
---

## ノート

Markdown の引用で書く、GitHub 式のアラート（`> [!NOTE]` `> [!TIP]` `> [!IMPORTANT]` `> [!WARNING]` `> [!CAUTION]`）を、色つきの箱で表示します。ショートコードではないので、ほかのテーマや GitHub でも、そのまま読めます。

> [!NOTE]
> 補足情報を書きます。

> [!TIP]
> 知っておくと便利なことを書きます。

> [!IMPORTANT]
> 見落とすと困ることを書きます。

> [!WARNING]
> 注意が必要なことを書きます。

> [!CAUTION]
> 取り返しがつかない操作の警告を書きます。

`[!TIP]` の続きに書いた文字は、見出しになります。箱の中の行は、すべて `> ` で始めます。コードや箇条書きも書けます。

> [!TIP] 見出しを変える
> `[!TIP]` の後ろに書いた文字が見出しです。
>
> - 箇条書き
> - `コード`

```markdown
> [!TIP] 見出しを変える
> `[!TIP]` の後ろに書いた文字が見出しです。
>
> - 箇条書き
> - `コード`
```

## タブ

{{< tab title="macOS" active="true" >}}
```bash
brew install hugo
```
{{< /tab >}}

{{< tab title="Linux" >}}
```bash
sudo dnf install hugo
```
{{< /tab >}}

{{< tab title="Windows" >}}
```powershell
winget install Hugo.Hugo.Extended
```
{{< /tab >}}

## タイムライン

経過を、時刻つきで並べて表示します。`timeline` の中に、1 件ごとに `event` を書きます。時刻（`time`）の新しいものが上に並び、いちばん新しい 1 件を「最新」として大きく表示します。

{{< timeline >}}
{{< event time="10:52" status="発生" >}}
共有フォルダで、ファイルの書き込みが遅くなる事象を確認しました。
{{< /event >}}
{{< event time="11:10" status="切り分け中" kind="warning" >}}
原因を調査しています。状態は、次のコマンドで確認できます。

```bash
systemctl status example
```
{{< /event >}}
{{< event time="12:40" status="復旧" >}}
すべての機能が復旧しました。
{{< /event >}}
{{< /timeline >}}

```markdown
{{</* timeline */>}}
{{</* event time="10:52" status="発生" */>}}
共有フォルダで、ファイルの書き込みが遅くなる事象を確認しました。
{{</* /event */>}}
{{</* event time="11:10" status="切り分け中" kind="warning" */>}}
原因を調査しています。
{{</* /event */>}}
{{</* event time="12:40" status="復旧" */>}}
すべての機能が復旧しました。
{{</* /event */>}}
{{</* /timeline */>}}
```

- 新しい経過は、下に書き足しても、上に書き足しても、同じ表示になります。時刻は、同じ `timeline` の中で、同じ書き方にそろえてください（`11:50` と `12/25 11:50` を混ぜない）。
- 「最新」より前の経過は、「これまでの経過」のボタンの中にたたみます。`{{</* timeline open=true */>}}` と書くと、たたまずに全部を表示します。
- 色は `kind` で決めます。`info`（青）・`tips`（緑）・`warning`（橙）・`danger`（赤）で、ノートの箱と同じ 4 色です。省くと、`status` の言葉（発生・調査中・対応中・復旧・予定など）から決めます。当てはまる言葉が無ければ、灰色です。
- `event` の本文は Markdown です。コード・箇条書き・ノート（`> [!NOTE]` など）も書けます。

実際のページの例は、[障害情報](/status/) にあります。

## チェックリスト

Markdown の標準の書き方です。`- [x]` は緑のチェック（済み）、`- [ ]` は空の丸（まだ）で表示します。ショートコードは要りません。

- [x] Markdown で記事を書く
- [x] プレビューで表示を確認する
- [ ] 変更を保存して公開する

```markdown
- [x] Markdown で記事を書く
- [x] プレビューで表示を確認する
- [ ] 変更を保存して公開する
```

表示だけなので、ページの上で押して付け外しすることはできません。

## 折り畳み

```details {title="設定の全文を表示する"}
折り畳みの中身です。Markdown がそのまま書けます。
```

## 図（Mermaid）

Mermaid 12.4.1 をテーマに同梱しています。図があるページだけローカルから読み込み、オフラインでも表示できます。

```mermaid
flowchart LR
  A[content/*.md] --> B(hugo)
  B --> C[public/]
  B --> D[検索インデックス]
```
