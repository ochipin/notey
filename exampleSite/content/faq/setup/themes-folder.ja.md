---
draft: false
title: "Hugo Modules を使わずに、themes/ に置いて使えますか？"
weight: 20
---
使えます。`themes/notey` に置いて、サイトの設定に `theme: notey` と書きます。

<!--more-->

## 手順

1. テーマを `themes/notey` に置く
   ```bash
   git submodule add https://github.com/ochipin/notey themes/notey
   ```
2. サイトの `hugo.yaml` に、テーマの名前を書く
   ```yaml
   theme: notey
   ```
3. プレビューで確かめる
   ```bash
   hugo server
   ```

設定の実例は、テーマに付いている `exampleSite/hugo.yaml` を参照してください。導入の手順は、[はじめに](/guides/getting-started/) にもあります。
