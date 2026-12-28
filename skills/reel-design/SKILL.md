---
name: reel-design
description: Design the 1080x1920 visual layout of a product promo reel — headline hierarchy, screenshot framing, brand color, and platform safe zones so app UI never covers text. Use when laying out a reel/Short, choosing headline text or brand colors, or reviewing why a vertical video looks cluttered or cut off.
---

# Reel design (1080x1920)

The renderer (`tools/render_reel.py`) implements this layout; this skill
is how you choose the inputs and judge the result.

## Layout (top to bottom)

1. **Progress bar** — thin brand-color bar on the very top edge.
2. **Product pill** — small brand-color label with the product name,
   below the top safe zone (~y=186).
3. **Headline** — the segment's one point, bold white, 3-7 words,
   max two lines. This is what a muted viewer reads first.
4. **Screenshot frame** — the real screenshot in a rounded, brand-color
   outlined frame that hugs its aspect ratio, with a slow zoom
   (1.00 → 1.06) so the frame feels alive without hiding UI.
5. **Caption pill** — bottom-third, above the platform UI zone,
   dark pill, white bold text, brand outline (see `reel-captions`).
6. **Background** — dark branded gradient with a soft brand-color
   glow. Dark backgrounds make screenshots and captions pop on every
   platform's feed.

## Safe zones (keep important content out)

1. **Top ~170px**: platform chrome (search, camera, live badges).
2. **Bottom ~320px**: caption text, username, music ticker, CTA
   buttons. The caption pill ends above this; nothing vital below it.
3. **Right ~140px** in the lower half: like/comment/share rail.
   Keep headline and caption text centered and inside ~920px width.

## Hierarchy rules

1. One message per segment: headline says it, screenshot proves it,
   caption narrates it. If headline and caption repeat word-for-word,
   rewrite one of them.
2. Brand color is an accent (pill, frame outline, progress, CTA
   button), never a background flood and never body text on dark.
   Check contrast: white text on the dark background; dark text on a
   light brand color.
3. Type scale is fixed by the renderer (headline 76px, caption 58px at
   1080 wide). If a headline wraps past two lines, shorten the words —
   do not shrink the type.
4. Consistent look across a series: same brand color, same pill,
   same outro. Recognition compounds; novelty per reel does not.

## Steps

1. Pick brand_color from the product's own logo/site (hex, e.g.
   `#A3E635`). If the product has no color yet, choose one accent and
   reuse it everywhere.
2. Write headlines (3-7 words each) matched to screenshots.
3. Render, extract start/middle/outro frames, and inspect at phone
   size: headline readable in 1 second, screenshot text legible,
   nothing important in the safe zones, caption not covering the
   screenshot's key UI.
4. Fix inputs (shorter headline, better screenshot, different brand
   color) and re-render rather than accepting a cluttered frame.

## Guardrails

- Real screenshots only; drawn cards labelled as the product are
  deceptive and viewers notice.
- No fake UI chrome (drawn like buttons, view counts, notifications)
  to imitate platform engagement.
- Keep text out of safe zones even if it "looks fine" in the file —
  the platform draws its UI over your video.

## Output format

```
Brand color: #RRGGBB (source: logo/site/user)
Headlines: 1) ... 2) ... 3) ...
Safe-zone check on extracted frames: pass / fixes: ...
Screenshot legibility at phone size: pass / re-capture: ...
```
