---
draft: false
title: "Shortcodes"
weight: 10
description: "Notes, tabs, timelines, cards, and collapsible sections"
params:
  icon: "code"
---

## Notes

{{< info >}}
Add supplementary information here.
{{< /info >}}

{{< tips >}}
Share helpful tips here.
{{< /tips >}}

{{< warning >}}
Highlight anything that needs extra care.
{{< /warning >}}

{{< danger >}}
Warn about actions that cannot be undone.
{{< /danger >}}

GitHub-style alerts written as Markdown blockquotes (`> [!NOTE]` `> [!TIP]` `> [!IMPORTANT]` `> [!WARNING]` `> [!CAUTION]`) render in the same boxes. Text after `[!NOTE]` on the same line becomes the title.

> [!WARNING]
> A blockquote alert renders as a warning box.

> [!TIP] Custom title
> The text after `[!TIP]` is used as the title.

## Tabs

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

## Timeline

Shows updates with their times. Write one `event` for each update inside a `timeline`. The newest time (`time`) is shown at the top, and the newest update is shown large, as "Latest".

{{< timeline >}}
{{< event time="10:52" status="Incident" >}}
We have confirmed that writing files to the shared folder is slow.
{{< /event >}}
{{< event time="11:10" status="Narrowing down" kind="warning" >}}
We are looking into the cause. The state can be checked with this command:

```bash
systemctl status example
```
{{< /event >}}
{{< event time="12:40" status="Resolved" >}}
All functions have been restored.
{{< /event >}}
{{< /timeline >}}

```markdown
{{</* timeline */>}}
{{</* event time="10:52" status="Incident" */>}}
We have confirmed that writing files to the shared folder is slow.
{{</* /event */>}}
{{</* event time="11:10" status="Narrowing down" kind="warning" */>}}
We are looking into the cause.
{{</* /event */>}}
{{</* event time="12:40" status="Resolved" */>}}
All functions have been restored.
{{</* /event */>}}
{{</* /timeline */>}}
```

- A new update may be added at the bottom or at the top: the result is the same. Write the times the same way within one `timeline` (do not mix `11:50` and `12/25 11:50`).
- Updates before the newest one are folded into the "Show earlier updates" button. `{{</* timeline open=true */>}}` shows them all.
- The color follows `kind`: `info` (blue), `tips` (green), `warning` (orange) or `danger` (red), the names of the note boxes. Without it, the color follows the word in `status` (incident, investigating, identified, resolved, scheduled and so on). Any other word is gray.
- The text of an `event` is Markdown. Code, lists and note boxes can be used.

For real pages, see [Status](/status/).

## Checklists

This is standard Markdown. `- [x]` shows a green check (done) and `- [ ]` an empty circle (not yet). No shortcode is needed.

- [x] Write the article in Markdown
- [x] Check it in the preview
- [ ] Save the changes and publish

```markdown
- [x] Write the article in Markdown
- [x] Check it in the preview
- [ ] Save the changes and publish
```

The marks only show a state: readers cannot change them on the page. To put a green check on every item of a list, the `checklist` shortcode can be used too.

## Collapsible sections

```details {title="Show the full configuration"}
This is the content of a collapsible section. You can use Markdown here.
```

## Diagrams (Mermaid)

The theme includes Mermaid 12.4.1. It loads locally only on pages with diagrams, so diagrams also display offline.

```mermaid
flowchart LR
  A[content/*.md] --> B(hugo)
  B --> C[public/]
  B --> D[Search index]
```
