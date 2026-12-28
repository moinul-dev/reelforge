# Contributing to ReelForge

Thanks for helping makers ship promo reels without a video budget.

## Ground rules

- **$0 by default.** New features must work with free/local tools
  (ffmpeg, Pillow, free TTS). Paid services may be documented as
  options, never required.
- **Real screenshots only.** Examples must use your own product or
  clearly labelled EXAMPLE placeholders.
- **One platform, one CTA.** Do not add stacked calls to action.
- **No hype.** No view/income guarantees in docs, skills, or templates.

## Development

```bash
python3 -m unittest discover -s tests -v
python3 examples/make_shots.py
python3 tools/render_reel.py examples/demo-config.json \
  -o examples/demo-reel.mp4 --thumbnail examples/thumbnail.png
```

Requirements: Python 3.10+, Pillow, ffmpeg/ffprobe on PATH.

## Pull requests

1. Keep skills in the same shape: frontmatter (`name`, `description`
   containing "Use when"), numbered steps, `## Guardrails`,
   `## Output format`. Tests enforce this.
2. Add or update tests for renderer changes; render the demo and
   inspect extracted frames before submitting visual changes.
3. Update `CHANGELOG.md` under an "Unreleased" heading.

## Reporting issues

Include your config JSON (remove anything private), the exact command,
the error output, and `ffmpeg -version` / Python version.
