---
name: reel-outro
description: Build the final 2.5 second outro card of a promo reel with exactly one platform-specific call to action — Instagram FOLLOW only, Facebook FOLLOW only, YouTube SUBSCRIBE only, LinkedIn Connect only — plus product name, tagline, and URL. Use when finishing a reel for a specific platform or fixing a video that asks viewers to follow, subscribe, and connect all at once.
---

# Reel outro — one platform, one CTA

A viewer can do one thing in the last 2.5 seconds. Asking for three
actions on three platforms gets zero. Each rendered reel targets one
platform and ends with that platform's action only; to post elsewhere,
re-render with the other platform (it takes one config field).

## Platform CTA table

| Platform | CTA button | Spoken/written line | Never say |
|---|---|---|---|
| Instagram | FOLLOW | Follow for more | subscribe, connect |
| Facebook | FOLLOW | Follow for more | subscribe, connect |
| YouTube | SUBSCRIBE | Subscribe for more | follow, connect |
| LinkedIn | CONNECT | Connect with me | follow, subscribe |

The renderer enforces this: `"platform"` in the config selects the CTA
via `outro_for_platform()`. There is no config option to stack CTAs,
on purpose.

## Outro card contents

1. Product name, large.
2. One-line tagline (the promise from the hook, restated).
3. CTA button in brand color with the single action word.
4. The matching line ("Follow for more" etc.).
5. Short URL the viewer can remember or tap from the caption
   (e.g. `example.com/taskflow`, no `https://` clutter).

Duration is 2.5s with a gentle zoom and fade-in — long enough to read
the URL, short enough not to feel like an ad break.

## Steps

1. Confirm the target platform with the user before rendering.
2. Set `"platform"` and `"url"` in the config; check the spoken CTA
   line in the script matches the same action word.
3. Render and extract the outro frame; verify CTA, product, tagline,
   and URL are correct and readable, with nothing in the bottom
   safe zone.
4. For multi-platform posting, render one file per platform and name
   them clearly: `reel-instagram.mp4`, `reel-youtube.mp4`, ...

## Guardrails

- Never stack CTAs in video, caption, or pinned comment for the same
  post. One post, one action.
- No fake urgency or engagement bait ("follow in 3 seconds or...")
  and no view/income promises on the outro card.
- The URL must be the real product URL the user controls; test it
  before delivering.

## Output format

```
Platform: instagram   CTA: FOLLOW   Line: Follow for more
Outro: <product> / <tagline> / <url>, 2.5s
Files rendered per platform: reel-instagram.mp4, ...
Outro frame checked: yes
```
