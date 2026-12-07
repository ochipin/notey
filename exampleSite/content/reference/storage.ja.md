---
draft: false
title: "大きなファイルへのリンク"
weight: 40
description: "Git に入れられないファイルを、サイトの外に置いて本文から使う"
params:
  icon: "database"
---

## 考え方

動画や計算結果のような大きなファイルは、サイトのリポジトリ（Git）には向きません。一度入れると、消しても履歴に残り、取得するたびに全員がダウンロードすることになります。

Notey は、こうしたファイルを**サイトの外の置き場**に置き、本文からは**ホスト名のないパス**で指す書き方に対応しています。置き場のサーバーと、読む人への配り方は、テーマの範囲の外です。

## サイトの設定

```yaml {title="hugo.yaml"}
params:
  storage:
    prefix: /storage   # 本文に書くパスの頭（既定値）
    base: ""           # 配る場所の頭。空なら、サイトと同じホスト
```

## 本文の書き方

置き場の中のパスの前に、頭（`/storage`）を付けて書きます。ホスト名は書きません。

```markdown
[計算結果](/storage/public/sim/result.tar)

![全体図](/storage/public/img/overview.png)
```

- 置き場のサーバーを移しても、テスト環境と本番で置き場が違っても、本文は変えずに済みます。
- 名前の中の空白や括弧は、`%20`・`%28` のように書きます。
- 頭は、ふつうのページや `static/` のファイルへのリンクと見分けるためのものです。

## 配る場所

読む人のブラウザに出る URL は、`base` で決まります。

| 配り方 | `base` | 読む人に出る URL |
|:--|:--|:--|
| サイトと同じホスト | 空 | `/storage/public/sim/result.tar`（サイトの `baseURL` の下） |
| 別のホスト | `https://files.example.com` | `https://files.example.com/storage/public/sim/result.tar` |

テスト環境と本番で置き場が違うときは、設定ファイルは変えずに、ビルドのときの環境変数で渡します。

```bash {title="terminal"}
HUGO_PARAMS_STORAGE_BASE=https://files.example.com hugo --minify
```

## テーマがすること

- 本文のリンク・画像・`video` などのパスが `prefix` で始まるとき、`base` があれば、その前に付けます。
- `base` が空なら、ほかのサイト内のパスと同じく、`baseURL` の下のパスにします。ファイルをサイトと同じ場所に置いて配れます。
- `params.storage` を書いていないサイトでは、何も変わりません。

{{< info >}}
Notey は、どのファイルがだれでも読めて、どれにログインが要るかを知りません。置き場の中をフォルダで分け、どのフォルダにログインを求めるかは、配る側のサーバーで決めます。
{{< /info >}}
