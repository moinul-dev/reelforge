---
name: reel-thumbnail
description: Make the cover/thumbnail frame for a promo reel or Short — real product screenshot, maximum 3-word headline, brand color, readable at grid size. Use when the user needs a reel cover, Shorts thumbnail, or profile-grid image for a product video.
---

# Reel thumbnail (cover frame)

On a profile grid your reel is a tiny rectangle next to nine others.
The cover has one job: a stranger understands the product and the
promise in under a second.

## The 3-word rule

1. Headline on the cover: **maximum 3 words.** "Plan your day",
   "Invoices in seconds", "Free SEO audit". If it needs a fourth
   word, the promise is not sharp yet.
2. The 3 words are the benefit, not the product name — the product
   pill already carries the name.
3. Test at grid size: shrink the cover to ~120px wide. If the words
   are not readable, shorten them or pick a cleaner screenshot.

## Composition

1. Same layout as the reel's first frame (dark branded background,
   product pill, headline, real screenshot in the rounded frame) so
   the grid and the video match. The renderer writes this with
   `--thumbnail cover.png`, using the first segment's screenshot and
   the first 3 words of its headline.
2. Choose the most recognizable screenshot — usually the main screen
   with realistic data, not a settings page.
3. Keep text inside the safe zones: grids crop covers differently
   per platform (often center-square), so keep headline and product
   name in the middle band, nothing vital at the very top/bottom.
4. One accent color (the brand color). No rainbow text, no arrows
   pointing at nothing, no shocked-face stock photos for a product.

## Steps

1. Pick the cover screenshot and 3-word headline with the user.
2. Render with `--thumbnail`, or extract a strong frame from the MP4:
   `ffmpeg -ss 1.5 -i reel.mp4 -frames:v 1 cover.png`
3. Inspect the cover full-size and shrunk to grid size; check the
   center-square crop still reads correctly.
4. Deliver the PNG alongside the MP4 and note where each platform
   lets you set a custom cover (Instagram/Facebook: cover picker at
   upload; YouTube Shorts: frame picker; LinkedIn: thumbnail upload).

## Guardrails

- The cover must show the real product; a cover promising a screen
  or result the video never shows is clickbait and erodes trust.
- No fake view counts, badges, or platform UI drawn onto the cover.
- Text on the cover is part of the message: no claims the product
  cannot back up.

## Output format

```
Cover: cover.png (1080x1920)
Headline (3 words): "..."
Screenshot used: seg N, <screen>
Grid-size + center-crop check: pass / fixes: ...
```
