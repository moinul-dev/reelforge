# Changelog

## v0.1.0 — 2026-12-28

First release.

- 9 agent skills: `reelforge` (orchestrator), `reel-script`,
  `reel-capture`, `reel-voice`, `reel-design`, `reel-captions`,
  `reel-outro`, `reel-thumbnail`, `reel-post`.
- `tools/render_reel.py`: config JSON → 1080x1920 30fps MP4 with
  Pillow frames + ffmpeg zoompan, word-timed caption chunks,
  platform-specific outro (one CTA per platform), optional voice WAV
  with synthesized music bed mixed underneath.
- `tools/estimate.py`: script seconds estimator, word budgets,
  caption timing preview.
- Example: placeholder EXAMPLE screenshots, demo config, rendered
  demo reel (18.5s), cover thumbnail, extracted frames.
- Templates: script hook formulas, per-platform caption templates,
  config template.
- Unit tests + GitHub Actions CI (tests and a tiny render smoke test).
