---
name: reel-voice
description: Produce the narration track for a promo reel at $0 — the user's own recording used exactly as recorded, or free TTS such as edge-tts or Piper — with pacing matched to segment timings and loudness normalized for platforms. Use when the user needs voiceover for a reel, asks about free text-to-speech, or supplies a voice recording.
---

# Reel voice

Three honest options, in order of trust: the user's own voice, free
TTS, or no voice (captions + music). Never a cloned voice without the
owner's explicit consent, and never a paid generator by default.

## Option A — user's own recording (best)

1. Give the user the final script with segment breaks and target
   seconds per segment (from `reel-script`).
2. Recording tips: quiet room, phone 20-30cm from mouth, one take per
   segment or one full take with pauses, normal speed — do not slow
   down "for clarity", it sounds unnatural.
3. Use the recording exactly as recorded: trim silence, normalize
   loudness, but do not replace, re-voice, or pitch-shift it.
4. Save as WAV (or convert: `ffmpeg -i take.m4a -ar 44100 voice.wav`)
   and set `"voice_wav": "voice.wav"` in the config. The renderer
   pads/trims to the reel length and loudness-normalizes to -16 LUFS.

## Option B — free TTS

1. **edge-tts** (free, online, many languages/voices):
   `pip install edge-tts`, then
   `edge-tts --voice en-US-AriaNeural --file script.txt --write-media voice.mp3`
   Convert to WAV for the config. Check the voice's terms for your use.
2. **Piper** (free, offline, runs on a laptop): download a voice model
   for the language, then
   `echo "script" | piper --model en_US-lessac-medium.onnx --output_file voice.wav`
   Quality varies by language; some languages have few/no good voices.
3. Generate per segment if timing drifts, so each segment's audio fits
   its seconds; adjust segment seconds to the real audio, not the
   other way round. Measure with
   `ffprobe -show_entries format=duration -of csv=p=0 voice.wav`.
4. Listen to the full TTS take before rendering. Fix mispronounced
   product names with phonetic spelling in the TTS input while keeping
   correct spelling in captions.

## Option C — captions + music only

1. Set no `voice_wav`, keep `"music": true`. The renderer adds a soft
   synthesized music bed (ffmpeg sine chord + arpeggio, not a licensed
   track) and the word-timed captions carry the message.
2. Captions must then be complete sentences, not fragments.

## Pacing and loudness

1. Target ~2.5 words/second. If narration overruns a segment, cut
   words or lengthen the segment — never speed audio past ~1.1x.
2. Music sits well under voice (renderer mixes the bed at low volume);
   if the user supplies their own music, confirm they have rights to
   post it on the target platform.
3. Final check: play the rendered reel; voice intelligible on a phone
   speaker, no clipping, no long silence before the outro.

## Guardrails

- TTS quality varies by language — say so, and offer the own-voice
  option when the available TTS voice sounds poor.
- Never clone or imitate a real person's voice without their consent.
- Disclose AI/TTS voice where the platform requires it (see
  `reel-post` checklist).

## Output format

```
Voice: own recording / edge-tts <voice> / Piper <model> / none
File: voice.wav, duration Xs (segments total Ys)
Pacing: fits / segments adjusted: ...
Listened end-to-end: yes; fixes made: ...
```
