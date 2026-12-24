---
draft: false
title: "Can I use Notey from themes/ without Hugo Modules?"
weight: 20
---
Yes. Put it in `themes/notey` and write `theme: notey` in the site configuration.

<!--more-->

## Steps

1. Put the theme in `themes/notey`
   ```bash
   git submodule add https://github.com/ochipin/notey themes/notey
   ```
2. Name the theme in the site's `hugo.yaml`
   ```yaml
   theme: notey
   ```
3. Check the preview
   ```bash
   hugo server
   ```

For a working configuration, see `exampleSite/hugo.yaml` in the theme. The steps are also in [Getting started](/guides/getting-started/).
