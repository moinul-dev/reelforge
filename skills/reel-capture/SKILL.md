---
name: reel-capture
description: Plan and prepare real product screenshots for a promo reel — shot list matched to script segments, capture settings, privacy cropping, and rights checks — because real screenshots outsell drawn placeholder cards. Use when the user provides a product URL or screenshots for a reel, or asks what to screenshot for a promo video.
---

# Reel capture — real screenshots

Viewers can smell a drawn mock-up. Every segment of the reel shows the
real product doing the thing the narration says. Your job: a shot list
the user (or a browser) can capture in minutes, cleaned and safe.

## Shot list

1. Map one screenshot to each script segment (from `reel-script`).
   The screenshot must show the exact action/benefit being narrated.
2. Prefer, in order: the product's main screen with realistic data,
   the key action mid-flow, the result screen, pricing/free-tier screen.
3. Write the list as: segment #, screen/state to capture, demo data to
   show, what to hide. Example: "Seg 2 — new-task form filled in with
   'Record the promo reel', reminder toggle on, no personal lists."

## Capture settings

1. Capture at the largest clean size available (full device screenshot
   or browser window at 2x). The renderer fits screenshots into a
   ~920px-wide frame; anything ≥900px wide stays sharp.
2. Portrait phone shots and landscape desktop shots both work — the
   frame hugs the screenshot's aspect ratio. Do not pre-crop to 9:16;
   cropping usually cuts off the UI that proves the feature.
3. Use demo/seed data with realistic names and numbers, never empty
   states ("No tasks yet" sells nothing) and never lorem ipsum.
4. Consistent theme across shots (all light or all dark), same account
   state, notifications and popups dismissed, battery/clock clutter
   cropped where the platform allows.

## Privacy and rights

1. Crop or blur: real customer names, emails, phone numbers, payment
   details, API keys, private messages, location data. Check corners
   and status bars, not just the center.
2. Only capture products the user owns or has permission to promote.
   Competitor screenshots, stock photos, and other creators' content
   need a licence; when in doubt, leave it out.
3. Logos of third parties (payment brands, app stores) only as the
   product itself displays them; do not add endorsement-looking badges.
4. Name files by segment: `shots/shot1.png`, `shots/shot2.png`, ... and
   reference them from the config in order.

## Steps

1. Read the script segments; draft the shot list table.
2. If given a URL and browser access, capture the screens yourself and
   show the user the captures before rendering.
3. If the user captures, give exact steps per shot (screen, data, taps).
4. Inspect every received screenshot at full size: readable text,
   no private data, no cropped-off buttons, right segment.
5. Fix or re-request bad shots before rendering — a blurry or leaky
   screenshot in the final reel is a failed delivery.

## Guardrails

- Never fabricate a screenshot of a feature that does not exist, and
  never present a drawn mock-up as the real product. Placeholder art
  must be labelled EXAMPLE (as in `examples/shots/`).
- Never publish a screenshot containing someone else's private data,
  even if the user supplied it — crop/blur and tell the user why.

## Output format

```
| Seg | Screen/state | Demo data | Hide/crop | File |
| 1 | Dashboard, 3 tasks | ... | account email | shots/shot1.png |
Privacy check: passed / items cropped: ...
Rights: user's own product / permission confirmed: ...
```
