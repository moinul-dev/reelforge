# ReelForge

![ReelForge — Product link in. Promo reel out.](assets/banner.svg)

**Product link in. Promo reel out.**

ReelForge is an agent skill pack plus a local renderer that turns a
product URL or screenshots into a ready-to-post promo Short/Reel:
script, real screenshots, voice, word-synced captions, a
platform-specific outro, a cover thumbnail, and a caption/hashtag
pack. Rendering is code — ffmpeg + Pillow on your own machine — so it
costs **$0** and needs no paid AI video generator.

## Why

Coding agents can already write and ship your product. The gap is the
30-second video that shows it to the world. Promo reels fail in
predictable ways: no hook in the first 2 seconds, drawn placeholder
cards instead of the real product, captions buried under app UI, and
an outro asking viewers to "follow, subscribe and connect" all at
once. ReelForge encodes the fixes as skills your agent follows, and a
renderer that enforces them (one platform, one CTA — there is
deliberately no config option to stack CTAs).

## How it works

```
product URL / screenshots
  → reel-script     hook first 2s, problem → product → benefit → CTA,
                    word budget ~2.5 words/sec (15s≈37, 30s≈75, 45s≈112)
  → reel-capture    one REAL screenshot per segment, privacy-cropped
  → reel-voice      your recording (used exactly) or free TTS
                    (edge-tts / Piper), or captions + music only
  → reel-design     1080x1920 layout, headline hierarchy, safe zones
  → reel-captions   3-5 word chunks synced to the voice, high contrast
  → reel-outro      exactly one CTA for the target platform (table below)
  → tools/render_reel.py   Pillow frames + ffmpeg zoompan → MP4 + cover
  → reel-thumbnail  cover frame, 3-word rule
  → reel-post       title / caption / hashtags + posting checklist
```

The renderer draws each segment (dark branded background, product
pill, headline, your screenshot in a rounded frame that hugs its
aspect ratio, progress bar), applies a slow zoom, overlays caption
chunks at their timed windows, appends a 2.5s outro card, and mixes
audio: your voice WAV loudness-normalized with a soft **synthesized**
music bed underneath, or the bed alone.

## Quickstart

Requirements: Python 3.10+, Pillow (`pip install Pillow`),
ffmpeg/ffprobe on PATH.

### 1. Install the skills

Claude Code (personal skills):

```bash
mkdir -p ~/.claude/skills
cp -r skills/* ~/.claude/skills/
```

Codex:

```bash
mkdir -p ~/.codex/skills
cp -r skills/* ~/.codex/skills/
```

Then ask your agent: *"Use reelforge to make a 30s Instagram reel for
my product at <URL>"* — it will follow the workflow above and hand you
the MP4, cover, and post pack.

### 2. Or render directly

```bash
python3 examples/make_shots.py
python3 tools/render_reel.py examples/demo-config.json \
  -o examples/demo-reel.mp4 --thumbnail examples/thumbnail.png
```

Real output from that command:

```
Rendered examples/demo-reel.mp4
  platform=instagram cta=FOLLOW segments=4 duration=18.5s size=3684067 bytes
  voice=no music=synthesized bed resolution=1080x1920 fps=30
```

Verified with ffprobe: H.264 video 1080x1920 at 30fps, AAC audio,
duration 18.5s (4 segments × 4s + 2.5s outro). The demo uses
placeholder screenshots labelled EXAMPLE — swap in real screenshots
of your product via `templates/config-template.json`.

### 3. Timing helpers

```bash
python3 tools/estimate.py "Your spoken script here"     # seconds estimate
python3 tools/estimate.py --budget 30                   # words that fit
python3 tools/estimate.py --captions "Caption text" --seconds 4
```

## Config

```json
{
  "product": "TaskFlow",
  "tagline": "Plan your day in seconds",
  "url": "example.com/taskflow",
  "brand_color": "#A3E635",
  "platform": "instagram",
  "music": true,
  "voice_wav": "voice.wav",
  "segments": [
    {"screenshot": "shots/shot1.png",
     "headline": "Your day, planned in seconds",
     "caption": "This is TaskFlow. Your whole day, planned in seconds.",
     "seconds": 4}
  ]
}
```

Screenshot/voice paths resolve relative to the config file first.
Invalid configs fail with field-specific errors (unknown platform,
missing screenshot, segment seconds outside 1-15, total over 45s).

## One platform, one CTA

| Platform | Outro CTA | Line | Never say |
|---|---|---|---|
| Instagram | **FOLLOW** | Follow for more | subscribe, connect |
| Facebook | **FOLLOW** | Follow for more | subscribe, connect |
| YouTube | **SUBSCRIBE** | Subscribe for more | follow, connect |
| LinkedIn | **CONNECT** | Connect with me | follow, subscribe |

Posting to several platforms? Render one file per platform — change
one config field, not the whole video.

## The 9 skills

| Skill | Job |
|---|---|
| `reelforge` | Master orchestrator: inputs → workflow → verified delivery |
| `reel-script` | Hook, structure, 15/30/45s word budgets |
| `reel-capture` | Shot list, real screenshots, privacy crop, rights |
| `reel-voice` | Own voice exactly as recorded, free TTS, loudness |
| `reel-design` | 1080x1920 layout, hierarchy, safe zones, brand color |
| `reel-captions` | Word timing, 3-5 word chunks, contrast |
| `reel-outro` | Single platform CTA card |
| `reel-thumbnail` | Cover frame, 3-word rule, grid-size test |
| `reel-post` | Title/caption/hashtags per platform, posting checklist |

Plus `templates/` (5 hook formulas, per-platform caption templates,
config template) and a fully rendered example in `examples/`
(demo reel, cover, extracted frames).

## Honest limits

- **No viral guarantee.** ReelForge makes a correct, watchable promo
  reel. Views depend on the product, hook, audience, and luck — no
  tool can promise reach, sales, or income.
- **TTS quality varies by language.** Free voices (edge-tts, Piper)
  are strong in some languages and weak or missing in others. Your
  own recorded voice is always an option and is used exactly as
  recorded.
- **Use screenshots you have rights to** — your own product, or
  material you have permission to promote. Crop out private data.
- **The built-in music is synthesized** (ffmpeg sine chord +
  arpeggio tones at low volume), not a licensed track. It will not
  trigger music copyright claims, and it will not sound like a
  commercial song either.
- Caption timing defaults to word-count-proportional splits of each
  segment; for frame-exact sync with a recording, align using TTS
  word timings or whisper (see `reel-captions`).
- Rendering is CPU work: the 18.5s demo took about a minute on a
  modest machine. Longer reels take proportionally longer.

## Roadmap

- Per-word caption highlighting (karaoke style) from TTS/whisper timings
- Screen-recording segments (scroll/tap capture) alongside screenshots
- Multi-platform batch render from one config (`--platforms all`)
- More layout themes while keeping safe zones and hierarchy rules
- Loudness/ducking polish for voice + music mixes

## Tests

```bash
python3 -m unittest discover -s tests -v
```

20 tests: config validation errors, outro per platform, caption
timing sums, script estimator, all 9 skill frontmatter, demo config.
CI also renders a tiny smoke reel and probes it with ffprobe.

## License

MIT — see [LICENSE](LICENSE).

Built by **Moinul Islam** (Bangladesh) · [moinulstudio.xyz](https://moinulstudio.xyz)
