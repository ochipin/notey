---
draft: false
title: "Links to large files"
weight: 40
description: "Keep files that do not belong in Git outside the site and use them from your pages"
params:
  icon: "database"
---

## The idea

Large files such as videos or simulation results do not belong in the site's Git repository. Once committed they stay in the history even after you delete them, and everyone downloads them on every clone.

Notey lets you keep these files in **storage outside the site** and refer to them from your pages with **a path that has no host name**. The storage server, and how the files reach readers, are outside the scope of the theme.

## Site configuration

```yaml {title="hugo.yaml"}
params:
  storage:
    prefix: /storage   # First part of the path written in pages (default)
    base: ""           # Where the files are served from. Empty means the site's own host
```

## Writing links

Put the prefix (`/storage`) in front of the path inside the storage. Do not write a host name.

```markdown
[Results](/storage/public/sim/result.tar)

![Overview](/storage/public/img/overview.png)
```

- Pages stay unchanged when the storage server moves, or when staging and production serve files from different places.
- Write spaces and parentheses in names as `%20`, `%28`, and so on.
- The prefix tells these links apart from links to ordinary pages and to files under `static/`.

## Where files are served from

`base` decides the URL that readers' browsers see.

| Serving from | `base` | URL readers get |
|:--|:--|:--|
| The site's own host | empty | `/storage/public/sim/result.tar` (under the site's `baseURL`) |
| Another host | `https://files.example.com` | `https://files.example.com/storage/public/sim/result.tar` |

When staging and production serve files from different places, leave the configuration file alone and pass the value in an environment variable at build time.

```bash {title="terminal"}
HUGO_PARAMS_STORAGE_BASE=https://files.example.com hugo --minify
```

## What the theme does

- When the path of a link, an image, a `video` and so on starts with `prefix`, the theme puts `base` in front of it, if `base` is set.
- When `base` is empty, the path is resolved under `baseURL` like any other path inside the site, so the files can be served from the same place as the site.
- A site that does not set `params.storage` is not affected.

{{< info >}}
Notey does not know which files anyone may read and which require sign-in. Split the storage into folders, and decide on the serving side which folders require sign-in.
{{< /info >}}
