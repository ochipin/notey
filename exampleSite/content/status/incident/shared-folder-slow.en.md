---
draft: false
title: "[Resolved] Slow writes to the shared folder"
date: 2026-12-24T10:52:00+09:00
description: "Writing files to the shared folder was slow. Service was restored at 12:40."
---

> [!TIP] Current status: resolved
> All functions are available as usual.

<!--more-->

| Item | Details |
|:--|:--|
| **Started** | December 24, 2026, around 10:40 |
| **Resolved** | December 24, 2026, 12:40 |
| **Affected** | The shared folder |
| **Impact** | Writing files was slow, and saving a large file could stop halfway. |

## Updates

The newest update is shown at the top.

{{< timeline >}}
{{< event time="10:52" status="Incident" >}}
We have confirmed that writing files to the shared folder is slow.
{{< /event >}}
{{< event time="11:10" status="Investigating" >}}
We are looking into the cause. Logging in and reading files work as usual.
{{< /event >}}
{{< event time="11:50" status="Identified" >}}
The cause has been found and recovery is under way. We expect service to be restored around 12:30.
{{< /event >}}
{{< event time="12:40" status="Resolved" >}}
All functions have been restored. Files can be saved as usual. We apologize for the inconvenience.
{{< /event >}}
{{< /timeline >}}

> [!WARNING] A request to users
> A save that stopped halfway is not retried automatically. Please check your files and save them again.

## Details

The notice sent to users:

> From around 10:40 until 12:40 on December 24, writing files to the shared folder was slow.
>
> The cause was a fault in one of the storage devices. The device was taken out of service, and service was restored at 12:40.
>
> To prevent a recurrence, the devices will be checked at shorter intervals.

## How this page is written

This page is a sample of an incident report.

- **The list**: the `_index.md` of the folder (`content/status/`) asks for `layout: news`. Articles are listed newest first, and the folders directly below (Incidents, Maintenance) are the categories.
- **Current status**: a note box, `> [!TIP]` (green), `> [!NOTE]` (blue), `> [!WARNING]` (orange) or `> [!CAUTION]` (red), with a heading (`> [!TIP] Current status: resolved`). It stands above the divider of the text, so the latest news (the `news` shortcode) shows it in the large box as well.
- **Updates**: a `timeline` with one `event` for each update. The newest time is shown at the top, so a new update is simply added at the bottom.

```markdown
{{</* timeline */>}}
{{</* event time="10:52" status="Incident" */>}}
We have confirmed that writing files to the shared folder is slow.
{{</* /event */>}}
{{</* event time="12:40" status="Resolved" */>}}
All functions have been restored.
{{</* /event */>}}
{{</* /timeline */>}}
```

For the colors and other details, see "Timeline" in [Shortcodes](/reference/shortcodes/).
