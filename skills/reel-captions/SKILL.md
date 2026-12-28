---
name: reel-captions
description: Create word-synced captions for a promo reel — timing from the voice track or segment duration, 3-5 words per chunk, high-contrast pill in the safe zone — since most viewers watch muted. Use when adding subtitles/captions to a reel or Short, timing caption chunks, or fixing captions that are too fast, too long, or covered by app UI.
---

# Reel captions

Most feed viewers start muted. Captions are not accessibility garnish;
they are the script, on screen, in sync.

## Rules

1. **3-5 words per chunk.** One chunk on screen at a time, replaced as
   the voice reaches the next words. Longer chunks get skimmed, not read.
2. **Sync to the voice.** Chunk timing follows the narration; when
   there is no voice, chunks divide the segment duration evenly by
   word count (the renderer's `split_caption_timing` does this).
3. **Exact words.** Captions match the spoken script word for word.
   If the voice says it, the caption shows it — including the product
   name spelled correctly even if TTS needed phonetic input.
4. **Contrast and placement.** White bold text on a dark pill with a
   brand outline, bottom-third, ending above the bottom ~320px where
   platform UI (username, music ticker, buttons) is drawn.
5. **No caption over key UI.** If the pill covers the screenshot's
   important button, shorten the caption or re-capture the shot —
   do not move captions into the safe zone.

## Getting timings

1. **From segment durations (default, no extra tools):** the renderer
   splits each segment's caption into 3-5 word chunks proportional to
   word count. Preview a split with:
   `python3 tools/estimate.py --captions "Your caption text" --seconds 4`
2. **From TTS:** edge-tts can emit word timings
   (`--write-subtitles subs.vtt`); use them to set segment seconds so
   chunks land on the spoken words.
3. **From a recording:** transcribe locally with whisper
   (`whisper voice.wav --word_timestamps True`) and align chunk
   boundaries to word starts. If transcription is garbled, fix the
   text by ear — never publish guessed captions.

## Steps

1. Take each segment's narration line as its caption (config field
   `caption`). Keep it identical to the voice script.
2. Check chunk splits and timing per segment with `tools/estimate.py`.
   A chunk shown for under ~0.5s is too fast: cut words or lengthen
   the segment.
3. Render and extract frames at several timestamps; confirm the chunk
   on screen matches the voice at that moment and sits in the safe zone.
4. Watch once fully muted: the reel must make sense with sound off.

## Guardrails

- Never invent caption text for audio you could not understand.
- No all-caps walls, no emoji spam inside captions; emphasis comes
  from timing and the headline.
- Captions in the same language as the voice. A translated caption
  track is a separate deliverable, labelled as such.

## Output format

```
| Seg | Caption | Chunks (words each) | Chunk seconds |
| 1 | ... | 4/4/3 | 1.45/1.45/1.10 |
Muted-watch check: makes sense / fixes: ...
Timing source: segment split / TTS timings / whisper
```
