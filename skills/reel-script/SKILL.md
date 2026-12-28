---
name: reel-script
description: Write the spoken script for a 15/30/45 second product promo reel — hook in the first 2 seconds, problem, product in action, benefit, single CTA — inside a strict word budget at about 2.5 words per second. Use when the user needs a reel/Short script, hook, voiceover text, or asks "what should the video say".
---

# Reel script

A promo reel is won or lost in the first 2 seconds and in the word
count. Write for the ear, not the page: short sentences, concrete
verbs, the product doing something visible on screen.

## Word budgets (~2.5 words/second spoken)

| Length | Total words | Segments (4-6s each) |
|---|---|---|
| 15s | ~37 words | 3 |
| 30s | ~75 words | 5-6 |
| 45s | ~112 words | 7-8 |

The 2.5s outro card is silent CTA time; budget words for the segments
only. Check any draft with `python3 tools/estimate.py "<script>"` or
`python3 tools/estimate.py --budget 30`.

## Structure

1. **Hook (0-2s, first segment).** Name the pain or the result, not the
   product name. "Your day, planned in seconds" beats "Introducing
   TaskFlow, a task management application". See
   `templates/script-templates.md` for five hook formulas.
2. **Problem (1 segment).** One sentence the viewer nods at. Specific
   beats generic: "sticky notes everywhere, deadlines still missed".
3. **Product in action (2-4 segments).** One visible action per
   segment, matched to the screenshot on screen: tap, type, done.
   Say what the viewer is seeing; never narrate a feature that is not
   on screen in that segment.
4. **Benefit/proof (1 segment).** The outcome, or honest proof (free
   tier, no card, works offline). Only claims the user can back up.
5. **CTA (last spoken line + outro card).** One action for the target
   platform only (see `reel-outro`), plus where to get it.

## Steps

1. Ask for: product, audience, the one feature that matters most,
   platform, length. If the user gave a URL, read it for real claims.
2. Draft 3 hooks from different formulas; pick the most specific one.
3. Write segment by segment: headline (3-7 words, on screen),
   caption/narration line (fits the segment's seconds), screenshot idea.
4. Count words per segment; cut until each fits its seconds at
   2.5 words/second. Cutting adjectives first, then whole clauses.
5. Read it aloud (or estimate) and fix anything that sounds written.
6. Hand the segment table to `reel-capture` and `reel-voice`.

## Guardrails

- No invented features, prices, user counts, or testimonials. If a claim
  is not on the product page or from the user, it does not go in.
- No view/income guarantees and no "this will go viral" language.
- One CTA, matching the platform. Never "follow and subscribe".
- Keep the product name pronounceable by TTS; spell it phonetically in
  the voice script if needed, correctly in captions.

## Output format

```
Length: 30s (~75 words)   Platform: instagram   CTA: FOLLOW
Hook options: 1) ... 2) ... 3) ...   Chosen: 1
| # | Sec | Headline | Narration/caption | Screenshot |
| 1 | 5 | ... | ... | ... |
Total narration words: N (fits ~Xs)
```
