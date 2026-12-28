#!/usr/bin/env python3
"""ReelForge renderer: config JSON -> 1080x1920 promo reel MP4.

Rendering pipeline (all local, $0):
  1. Pillow renders one branded base frame per segment (dark background,
     headline, real screenshot in a rounded frame, progress bar) plus one
     transparent caption-pill overlay per caption chunk.
  2. ffmpeg applies a slow zoompan zoom to each segment and overlays the
     caption chunks at their word-timed windows.
  3. A 2.5s outro card with the single platform CTA is appended.
  4. Audio: your voice WAV if supplied, with a soft synthesized music bed
     mixed underneath; otherwise the synthesized bed alone (or silence
     when "music": false). The music is synthesized with ffmpeg sine
     chord + arpeggio tones -- it is not a licensed track.

Usage:
    python3 tools/render_reel.py examples/demo-config.json -o examples/demo-reel.mp4
    python3 tools/render_reel.py config.json -o reel.mp4 --thumbnail cover.png
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH, HEIGHT, FPS = 1080, 1920, 30
OUTRO_SECONDS = 2.5
MAX_TOTAL_SECONDS = 45.0
PLATFORMS = ("instagram", "facebook", "youtube", "linkedin")

# Exactly one call to action per platform. Never stack CTAs: a reel made
# for one platform asks for that platform's action only.
OUTROS = {
    "instagram": {"cta": "FOLLOW", "line": "Follow for more"},
    "facebook": {"cta": "FOLLOW", "line": "Follow for more"},
    "youtube": {"cta": "SUBSCRIBE", "line": "Subscribe for more"},
    "linkedin": {"cta": "CONNECT", "line": "Connect with me"},
}

FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]
FONT_CANDIDATES_REGULAR = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
]


class ConfigError(ValueError):
    """Raised when the reel config is invalid. Message names the field."""


# --------------------------------------------------------------------------
# Pure helpers (importable, unit-tested)
# --------------------------------------------------------------------------

def outro_for_platform(platform: str) -> dict:
    """Return {'cta': ..., 'line': ...} for a platform. One CTA only."""
    key = str(platform).strip().lower()
    if key not in OUTROS:
        raise ConfigError(
            f"platform: {platform!r} is not supported; "
            f"use one of {', '.join(PLATFORMS)}"
        )
    return dict(OUTROS[key])


def estimate_script_seconds(text: str, words_per_second: float = 2.5) -> float:
    """Estimate spoken duration of a script at ~2.5 words/second."""
    if words_per_second <= 0:
        raise ValueError("words_per_second must be > 0")
    words = len(str(text).split())
    return round(words / words_per_second, 2)


def word_budget(seconds: float, words_per_second: float = 2.5) -> int:
    """How many spoken words fit in `seconds` at ~2.5 words/second."""
    if seconds <= 0:
        raise ValueError("seconds must be > 0")
    return int(seconds * words_per_second)


def split_caption_timing(caption: str, duration: float,
                         words_per_chunk: int = 4) -> list:
    """Split a caption into 3-5 word chunks with start/end times.

    Chunk durations are proportional to their word count and sum exactly
    to `duration` (the last chunk ends at `duration`).
    Returns [{'text': str, 'start': float, 'end': float}, ...].
    """
    if duration <= 0:
        raise ValueError("duration must be > 0")
    if not 1 <= words_per_chunk <= 8:
        raise ValueError("words_per_chunk must be between 1 and 8")
    words = str(caption).split()
    if not words:
        return []
    chunks = [words[i:i + words_per_chunk]
              for i in range(0, len(words), words_per_chunk)]
    # Avoid a lonely 1-word tail chunk when it can join the previous one.
    if len(chunks) > 1 and len(chunks[-1]) == 1 and len(chunks[-2]) < 5:
        chunks[-2].extend(chunks.pop())
    total_words = len(words)
    result, cursor = [], 0.0
    for i, chunk in enumerate(chunks):
        if i == len(chunks) - 1:
            end = float(duration)
        else:
            end = cursor + duration * len(chunk) / total_words
        result.append({"text": " ".join(chunk),
                       "start": round(cursor, 3), "end": round(end, 3)})
        cursor = end
    return result


_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def _resolve(path_value: str, base_dir: Path) -> Path:
    p = Path(path_value).expanduser()
    if p.is_absolute():
        return p
    candidate = base_dir / p
    return candidate if candidate.exists() else Path.cwd() / p


def validate_config(config, base_dir=".") -> dict:
    """Validate a config dict and return a normalized copy.

    Raises ConfigError with a field-specific message on any problem.
    Screenshot / voice paths are resolved relative to `base_dir`
    (the config file's folder) first, then the current directory.
    """
    base = Path(base_dir)
    if not isinstance(config, dict):
        raise ConfigError("config: top level must be a JSON object")

    product = config.get("product")
    if not isinstance(product, str) or not product.strip():
        raise ConfigError("product: required, a non-empty string")

    platform = str(config.get("platform", "")).strip().lower()
    outro_for_platform(platform)  # raises ConfigError naming the field

    brand_color = config.get("brand_color", "#A3E635")
    if not isinstance(brand_color, str) or not _HEX_RE.match(brand_color):
        raise ConfigError(
            f"brand_color: {brand_color!r} must be a hex color like '#A3E635'")

    tagline = config.get("tagline", "")
    if not isinstance(tagline, str):
        raise ConfigError("tagline: must be a string")
    url = config.get("url", "")
    if not isinstance(url, str):
        raise ConfigError("url: must be a string")

    music = config.get("music", True)
    if not isinstance(music, bool):
        raise ConfigError("music: must be true or false")

    voice_wav = config.get("voice_wav")
    voice_path = None
    if voice_wav:
        if not isinstance(voice_wav, str):
            raise ConfigError("voice_wav: must be a file path string")
        voice_path = _resolve(voice_wav, base)
        if not voice_path.is_file():
            raise ConfigError(f"voice_wav: file not found: {voice_wav}")

    segments = config.get("segments")
    if not isinstance(segments, list) or not segments:
        raise ConfigError("segments: required, a non-empty list")
    if len(segments) > 12:
        raise ConfigError("segments: at most 12 segments per reel")

    normalized_segments = []
    total = 0.0
    for i, seg in enumerate(segments):
        where = f"segments[{i}]"
        if not isinstance(seg, dict):
            raise ConfigError(f"{where}: must be an object")
        shot = seg.get("screenshot")
        if not isinstance(shot, str) or not shot.strip():
            raise ConfigError(f"{where}.screenshot: required, a file path")
        shot_path = _resolve(shot, base)
        if not shot_path.is_file():
            raise ConfigError(f"{where}.screenshot: file not found: {shot}")
        headline = seg.get("headline", "")
        caption = seg.get("caption", "")
        if not isinstance(headline, str):
            raise ConfigError(f"{where}.headline: must be a string")
        if not isinstance(caption, str):
            raise ConfigError(f"{where}.caption: must be a string")
        seconds = seg.get("seconds")
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
            raise ConfigError(f"{where}.seconds: required, a number")
        if not 1.0 <= float(seconds) <= 15.0:
            raise ConfigError(
                f"{where}.seconds: {seconds} is outside 1-15 seconds")
        total += float(seconds)
        normalized_segments.append({
            "screenshot": str(shot_path),
            "headline": headline.strip(),
            "caption": caption.strip(),
            "seconds": float(seconds),
        })

    if total + OUTRO_SECONDS > MAX_TOTAL_SECONDS:
        raise ConfigError(
            f"segments: total {total:.1f}s + {OUTRO_SECONDS}s outro exceeds "
            f"the {MAX_TOTAL_SECONDS:.0f}s reel limit; shorten the script")

    return {
        "product": product.strip(),
        "tagline": tagline.strip(),
        "url": url.strip(),
        "brand_color": brand_color,
        "platform": platform,
        "music": music,
        "voice_wav": str(voice_path) if voice_path else None,
        "segments": normalized_segments,
        "segments_seconds": total,
        "total_seconds": total + OUTRO_SECONDS,
    }


def load_config(config_path) -> dict:
    path = Path(config_path)
    if not path.is_file():
        raise ConfigError(f"config: file not found: {config_path}")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"config: invalid JSON in {path}: {exc}") from exc
    return validate_config(raw, base_dir=path.resolve().parent)


# --------------------------------------------------------------------------
# Pillow frame rendering
# --------------------------------------------------------------------------

def _font(size: int, bold: bool = True):
    for candidate in (FONT_CANDIDATES_BOLD if bold
                      else FONT_CANDIDATES_REGULAR):
        if os.path.isfile(candidate):
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def _hex_to_rgb(value: str):
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def _wrap(draw, text, font, max_width):
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _draw_centered(draw, text, y, font, fill, max_width=920, line_gap=10):
    """Draw wrapped centered text starting at y; return the next y."""
    for line in _wrap(draw, text, font, max_width):
        w = draw.textlength(line, font=font)
        bbox = draw.textbbox((0, 0), line, font=font)
        draw.text(((WIDTH - w) / 2, y), line, font=font, fill=fill)
        y += (bbox[3] - bbox[1]) + line_gap
    return y


def _background(brand_rgb):
    """Dark branded background: vertical gradient + soft brand glow."""
    top, bottom = (10, 12, 10), (22, 28, 20)
    img = Image.new("RGB", (WIDTH, HEIGHT), top)
    draw = ImageDraw.Draw(img)
    for y in range(HEIGHT):
        t = y / HEIGHT
        draw.line([(0, y), (WIDTH, y)],
                  fill=tuple(int(top[i] + (bottom[i] - top[i]) * t)
                             for i in range(3)))
    glow = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-420, -520, 620, 520], fill=tuple(c // 3 for c in brand_rgb))
    gd.ellipse([640, 1420, 1520, 2300],
               fill=tuple(c // 4 for c in brand_rgb))
    glow = glow.filter(ImageFilter.GaussianBlur(180))
    return Image.blend(img, Image.blend(img, glow, 0.55), 0.8)


def _paste_screenshot(base, shot_path, box, brand_rgb):
    """Fit a real screenshot inside a rounded frame box (contain, no crop
    of the screenshot's content beyond letterboxing)."""
    x0, y0, x1, y1 = box
    frame_w, frame_h = x1 - x0, y1 - y0
    shot = Image.open(shot_path).convert("RGB")
    shot.thumbnail((frame_w - 24, frame_h - 24), Image.LANCZOS)
    frame = Image.new("RGB", (frame_w, frame_h), (24, 28, 24))
    frame.paste(shot, ((frame_w - shot.width) // 2,
                       (frame_h - shot.height) // 2))
    mask = Image.new("L", (frame_w, frame_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, frame_w - 1, frame_h - 1], radius=44, fill=255)
    base.paste(frame, (x0, y0), mask)
    draw = ImageDraw.Draw(base)
    draw.rounded_rectangle(box, radius=44, outline=brand_rgb, width=5)


def render_segment_frame(config, segment, progress_fraction):
    """Base frame: progress bar, product pill, headline, screenshot.

    Layout respects platform safe zones: nothing important in the top
    ~170px or bottom ~320px where app UI sits. Captions are overlaid
    separately so they can change word-by-word over the zoom.
    """
    brand = _hex_to_rgb(config["brand_color"])
    img = _background(brand)
    draw = ImageDraw.Draw(img)

    # Progress bar along the very top edge.
    draw.rectangle([0, 0, WIDTH, 10], fill=(255, 255, 255))
    draw.rectangle([0, 0, int(WIDTH * min(max(progress_fraction, 0), 1)), 10],
                   fill=brand)

    # Product pill.
    pill_font = _font(40)
    label = config["product"].upper()
    tw = draw.textlength(label, font=pill_font)
    px0, py0 = (WIDTH - tw) / 2 - 34, 186
    draw.rounded_rectangle([px0, py0, px0 + tw + 68, py0 + 78],
                           radius=39, fill=brand)
    draw.text(((WIDTH - tw) / 2, py0 + 14), label,
              font=pill_font, fill=(12, 16, 10))

    # Headline (the hook / point of this segment).
    y = 310
    if segment["headline"]:
        y = _draw_centered(draw, segment["headline"], y, _font(76),
                           (255, 255, 255), max_width=940, line_gap=14)

    # Screenshot frame: below headline, above caption zone. The frame
    # hugs the screenshot's aspect ratio (portrait phone shots get a
    # tall narrow frame, landscape desktop shots a wide short one).
    frame_top = max(y + 36, 520)
    zone_h = 1340 - frame_top
    with Image.open(segment["screenshot"]) as probe:
        aspect = probe.width / max(probe.height, 1)
    frame_w = min(WIDTH - 160, max(460, int(zone_h * aspect) + 24))
    frame_h = min(zone_h, int((frame_w - 24) / aspect) + 24)
    fx0 = (WIDTH - frame_w) // 2
    fy0 = frame_top + (zone_h - frame_h) // 2
    _paste_screenshot(img, segment["screenshot"],
                      (fx0, fy0, fx0 + frame_w, fy0 + frame_h), brand)
    return img


def render_caption_overlay(text, brand_rgb):
    """Transparent 1080x1920 overlay with one caption chunk in a pill,
    bottom-third but above the platform UI safe zone."""
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = _font(58)
    lines = _wrap(draw, text, font, 820)
    line_h = 72
    pill_h = line_h * len(lines) + 44
    widest = max(draw.textlength(line, font=font) for line in lines)
    pill_w = min(widest + 96, WIDTH - 120)
    x0, y0 = (WIDTH - pill_w) / 2, 1420
    draw.rounded_rectangle([x0, y0, x0 + pill_w, y0 + pill_h], radius=36,
                           fill=(8, 10, 8, 225), outline=brand_rgb + (255,),
                           width=4)
    y = y0 + 24
    for line in lines:
        w = draw.textlength(line, font=font)
        draw.text(((WIDTH - w) / 2, y), line, font=font,
                  fill=(255, 255, 255, 255))
        y += line_h
    return img


def render_outro_frame(config):
    """Final card: single platform CTA + product + tagline + URL."""
    brand = _hex_to_rgb(config["brand_color"])
    outro = outro_for_platform(config["platform"])
    img = _background(brand)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, WIDTH, 10], fill=brand)

    y = 520
    y = _draw_centered(draw, config["product"], y, _font(104),
                       (255, 255, 255), max_width=940, line_gap=16)
    if config["tagline"]:
        y = _draw_centered(draw, config["tagline"], y + 8, _font(48, bold=False),
                           (220, 228, 218), max_width=880, line_gap=12)

    # CTA button.
    cta_font = _font(72)
    tw = draw.textlength(outro["cta"], font=cta_font)
    by = y + 90
    draw.rounded_rectangle([(WIDTH - tw) / 2 - 70, by,
                            (WIDTH + tw) / 2 + 70, by + 150],
                           radius=75, fill=brand)
    draw.text(((WIDTH - tw) / 2, by + 34), outro["cta"],
              font=cta_font, fill=(12, 16, 10))
    y = by + 210
    y = _draw_centered(draw, outro["line"], y, _font(46, bold=False),
                       (220, 228, 218))
    if config["url"]:
        _draw_centered(draw, config["url"], y + 26, _font(50),
                       brand, max_width=940)
    return img


def render_thumbnail(config):
    """Cover frame: first screenshot + a max-3-word headline."""
    first = config["segments"][0]
    words = (first["headline"] or config["product"]).split()
    thumb_segment = dict(first, headline=" ".join(words[:3]))
    return render_segment_frame(config, thumb_segment, 0.0)


# --------------------------------------------------------------------------
# ffmpeg assembly
# --------------------------------------------------------------------------

def _run(cmd):
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        tail = "\n".join((proc.stderr or proc.stdout).splitlines()[-12:])
        raise RuntimeError(f"ffmpeg failed ({' '.join(cmd[:3])} ...):\n{tail}")
    return proc


def _music_filter_source(duration: float) -> str:
    """ffmpeg lavfi source: soft sine chord pad + gentle arpeggio.

    Synthesized tones only -- not a licensed track, no rights issue.
    """
    arp_freq = (
        "if(eq(mod(floor(t/0.5),4),0),523.25,"
        "if(eq(mod(floor(t/0.5),4),1),659.25,"
        "if(eq(mod(floor(t/0.5),4),2),783.99,1046.50)))"
    )
    expr = (
        "0.045*sin(2*PI*261.63*t)+0.036*sin(2*PI*329.63*t)"
        "+0.030*sin(2*PI*392.00*t)+0.028*sin(2*PI*130.81*t)"
        f"+0.055*sin(PI*mod(t,0.5)/0.5)*sin(2*PI*({arp_freq})*t)"
    )
    return f"aevalsrc=exprs='{expr}':s=44100:d={duration:.3f}"


def _render_segment_video(config, segment, index, elapsed, tmp: Path) -> Path:
    seconds = segment["seconds"]
    frames = max(2, int(round(seconds * FPS)))
    progress = (elapsed + seconds / 2) / config["total_seconds"]
    base_png = tmp / f"seg{index:02d}_base.png"
    render_segment_frame(config, segment, progress).save(base_png)

    brand = _hex_to_rgb(config["brand_color"])
    chunks = split_caption_timing(segment["caption"], seconds)
    inputs = ["-i", str(base_png)]
    for j, _chunk in enumerate(chunks):
        overlay_png = tmp / f"seg{index:02d}_cap{j:02d}.png"
        render_caption_overlay(_chunk["text"], brand).save(overlay_png)
        inputs += ["-loop", "1", "-t", f"{seconds:.3f}", "-i", str(overlay_png)]

    # Upscale 2x before zoompan to keep the slow zoom smooth, then zoom
    # 1.00 -> 1.06 across the segment, centered.
    zoom = f"1+0.06*on/{frames - 1}"
    filters = [
        f"[0:v]scale={WIDTH * 2}:{HEIGHT * 2},"
        f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        f":d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},format=yuv420p[v0]"
    ]
    current = "v0"
    for j, chunk in enumerate(chunks):
        nxt = f"v{j + 1}"
        filters.append(
            f"[{current}][{j + 1}:v]overlay=0:0:"
            f"enable='between(t,{chunk['start']:.3f},{chunk['end']:.3f})'"
            f"[{nxt}]")
        current = nxt

    out = tmp / f"seg{index:02d}.mp4"
    _run(["ffmpeg", "-y", *inputs,
          "-filter_complex", ";".join(filters),
          "-map", f"[{current}]", "-t", f"{seconds:.3f}",
          "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast",
          "-crf", "18", "-pix_fmt", "yuv420p", str(out)])
    return out


def _render_outro_video(config, tmp: Path) -> Path:
    png = tmp / "outro.png"
    render_outro_frame(config).save(png)
    frames = int(round(OUTRO_SECONDS * FPS))
    zoom = f"1+0.03*on/{frames - 1}"
    out = tmp / "outro.mp4"
    _run(["ffmpeg", "-y", "-i", str(png),
          "-vf", (f"scale={WIDTH * 2}:{HEIGHT * 2},"
                  f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)'"
                  f":y='ih/2-(ih/zoom/2)':d={frames}"
                  f":s={WIDTH}x{HEIGHT}:fps={FPS},"
                  f"fade=t=in:st=0:d=0.35,format=yuv420p"),
          "-t", f"{OUTRO_SECONDS:.3f}", "-r", str(FPS),
          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
          "-pix_fmt", "yuv420p", str(out)])
    return out


def render(config: dict, output_path, thumbnail_path=None) -> dict:
    """Render a validated config to MP4. Returns render facts."""
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg not found on PATH; install ffmpeg first")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    total = config["total_seconds"]

    with tempfile.TemporaryDirectory(prefix="reelforge-") as tmp_name:
        tmp = Path(tmp_name)
        parts, elapsed = [], 0.0
        for i, segment in enumerate(config["segments"]):
            parts.append(_render_segment_video(config, segment, i,
                                               elapsed, tmp))
            elapsed += segment["seconds"]
        parts.append(_render_outro_video(config, tmp))

        concat_list = tmp / "concat.txt"
        concat_list.write_text(
            "".join(f"file '{p}'\n" for p in parts), encoding="utf-8")

        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0",
               "-i", str(concat_list)]
        voice = config["voice_wav"]
        music = config["music"]
        if voice:
            cmd += ["-i", voice]
        if music:
            cmd += ["-f", "lavfi", "-i", _music_filter_source(total)]

        fade_out_start = max(0.0, total - 0.8)
        if voice and music:
            audio_filter = (
                f"[1:a]aresample=44100,apad,atrim=0:{total:.3f},"
                f"loudnorm=I=-16:TP=-1.5:LRA=11[voice];"
                f"[2:a]volume=0.45,afade=t=in:st=0:d=0.6,"
                f"afade=t=out:st={fade_out_start:.3f}:d=0.8[bed];"
                f"[voice][bed]amix=inputs=2:duration=first:"
                f"dropout_transition=0[aout]")
            cmd += ["-filter_complex", audio_filter,
                    "-map", "0:v", "-map", "[aout]"]
        elif voice:
            cmd += ["-filter_complex",
                    f"[1:a]aresample=44100,apad,atrim=0:{total:.3f},"
                    f"loudnorm=I=-16:TP=-1.5:LRA=11[aout]",
                    "-map", "0:v", "-map", "[aout]"]
        elif music:
            cmd += ["-filter_complex",
                    f"[1:a]afade=t=in:st=0:d=0.6,"
                    f"afade=t=out:st={fade_out_start:.3f}:d=0.8[aout]",
                    "-map", "0:v", "-map", "[aout]"]
        else:
            cmd += ["-f", "lavfi", "-i",
                    f"anullsrc=channel_layout=stereo:sample_rate=44100",
                    "-map", "0:v", "-map", "1:a"]

        cmd += ["-t", f"{total:.3f}", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
                "-movflags", "+faststart", str(output)]
        _run(cmd)

    if thumbnail_path:
        thumb = Path(thumbnail_path)
        thumb.parent.mkdir(parents=True, exist_ok=True)
        render_thumbnail(config).save(thumb)

    return {
        "output": str(output),
        "platform": config["platform"],
        "cta": outro_for_platform(config["platform"])["cta"],
        "segments": len(config["segments"]),
        "duration_seconds": round(total, 2),
        "size_bytes": output.stat().st_size,
        "voice": bool(config["voice_wav"]),
        "music": "synthesized bed" if config["music"] else "none",
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Render a 1080x1920 promo reel from a ReelForge config.")
    parser.add_argument("config", help="path to config JSON")
    parser.add_argument("-o", "--output", required=True,
                        help="output MP4 path")
    parser.add_argument("--thumbnail", help="also write a cover PNG here")
    args = parser.parse_args(argv)
    try:
        config = load_config(args.config)
        facts = render(config, args.output, args.thumbnail)
    except (ConfigError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Rendered {facts['output']}")
    print(f"  platform={facts['platform']} cta={facts['cta']} "
          f"segments={facts['segments']} "
          f"duration={facts['duration_seconds']}s "
          f"size={facts['size_bytes']} bytes")
    print(f"  voice={'yes' if facts['voice'] else 'no'} "
          f"music={facts['music']} resolution={WIDTH}x{HEIGHT} fps={FPS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
