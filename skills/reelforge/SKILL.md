---
name: reelforge
description: Turn a product URL or screenshots into a ready-to-post 1080x1920 promo Short/Reel with script, real screenshots, voice, word-synced captions, platform-specific outro, thumbnail, and caption pack, rendered locally with ffmpeg and Pillow at $0. Use when the user asks for a product promo reel, Short, TikTok/Reels/Shorts video, launch video, or "make a video for my product/app/site".
---

# ReelForge — master orchestrator

You are producing one vertical promo video (1080x1920, 15-45s) for one
product, for one platform, plus its thumbnail and posting pack. Rendering
is code (`tools/render_reel.py`, ffmpeg + Pillow), never a paid AI video
generator. Real product screenshots carry the visuals; drawn placeholder
cards do not.

## Inputs to collect first

1. Product name, one-line tagline, and URL.
2. Screenshots, or a URL you can screenshot. If neither exists, ask —
   do not invent a fake UI and present it as the product.
3. Target platform: `instagram`, `facebook`, `youtube`, or `linkedin`.
   One reel = one platform = one call to action.
4. Brand color (hex). If unknown, sample it from the product's logo/site.
5. Voice choice: user's own recording, free TTS, or captions + music only.
6. Target length: 15s, 30s, or 45s (default 30s).

## Workflow

1. **Script** — follow `reel-script`: hook in the first 2 seconds, then
   problem → product in action → proof/benefit → single CTA. Stay inside
   the word budget (~2.5 words/second).
2. **Capture** — follow `reel-capture`: one real screenshot per script
   segment, privacy-cropped, only material the user has rights to.
3. **Voice** — follow `reel-voice`: record or generate the narration,
   one WAV for the whole script, timed to the segments.
4. **Design + captions** — follow `reel-design` and `reel-captions`:
   headline per segment, 3-5 word caption chunks synced to the voice.
5. **Outro** — follow `reel-outro`: exactly the target platform's CTA
   (Instagram/Facebook FOLLOW, YouTube SUBSCRIBE, LinkedIn Connect).
6. **Config** — write `config.json` (see `templates/config-template.json`):
   product, tagline, url, brand_color, platform, segments
   [{screenshot, headline, caption, seconds}], voice_wav, music.
7. **Render** — run:
   `python3 tools/render_reel.py config.json -o reel.mp4 --thumbnail cover.png`
8. **Verify before delivering** — ffprobe the MP4 (1080x1920, 30fps,
   duration = segments + 2.5s outro, audio stream present), extract
   frames at the start, middle, and outro, and actually look at them:
   headline readable, screenshot sharp and uncropped, captions inside
   the safe zone, outro CTA matches the platform.
9. **Thumbnail + post pack** — follow `reel-thumbnail` and `reel-post`:
   cover frame, title, caption, hashtags, posting checklist.
10. **Deliver** — the MP4, cover PNG, and post pack together, with the
    honest limits stated (see Guardrails).

## Guardrails

- Never promise views, virality, sales, or income. A good reel is
  necessary, not sufficient; say so plainly if asked.
- Only use screenshots, logos, and music the user has rights to. The
  renderer's built-in music bed is synthesized tones, labelled as such.
- Never stack CTAs ("follow, subscribe and connect") — one platform,
  one action. Re-render per platform instead of reposting the same file.
- The user's own recorded voice is used exactly as recorded; never
  replace or clone a voice without explicit consent.
- If a step cannot be verified (e.g. real-phone playback), say which
  part is unverified instead of claiming it works everywhere.

## Output format

```
Reel: <file>.mp4 — <seconds>s, 1080x1920, platform=<platform>, CTA=<cta>
Cover: <file>.png
Script: <full spoken script>
Post pack: title / caption / hashtags (from reel-post)
Verified: ffprobe facts + frames checked
Unverified: <anything not checked, or "none">
```
