#!/usr/bin/env python3
"""ReelForge unit tests: python3 -m unittest discover -s tests -v"""

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from render_reel import (  # noqa: E402
    ConfigError,
    estimate_script_seconds,
    load_config,
    outro_for_platform,
    split_caption_timing,
    validate_config,
    word_budget,
)

SKILLS = [
    "reelforge", "reel-script", "reel-capture", "reel-voice",
    "reel-design", "reel-captions", "reel-outro", "reel-thumbnail",
    "reel-post",
]

BASE_CONFIG = {
    "product": "TaskFlow",
    "tagline": "Plan your day in seconds",
    "url": "example.com/taskflow",
    "brand_color": "#A3E635",
    "platform": "instagram",
    "music": True,
    "segments": [
        {"screenshot": "shots/shot1.png", "headline": "Hook",
         "caption": "Your day planned in seconds", "seconds": 4},
    ],
}


def valid_config(**overrides):
    config = copy.deepcopy(BASE_CONFIG)
    config.update(overrides)
    return validate_config(config, base_dir=ROOT / "examples")


class OutroTests(unittest.TestCase):
    def test_outro_per_platform_single_cta(self):
        self.assertEqual(outro_for_platform("instagram")["cta"], "FOLLOW")
        self.assertEqual(outro_for_platform("facebook")["cta"], "FOLLOW")
        self.assertEqual(outro_for_platform("youtube")["cta"], "SUBSCRIBE")
        self.assertEqual(outro_for_platform("linkedin")["cta"], "CONNECT")

    def test_outro_is_case_insensitive(self):
        self.assertEqual(outro_for_platform("YouTube")["cta"], "SUBSCRIBE")

    def test_outro_rejects_unknown_platform(self):
        with self.assertRaises(ConfigError):
            outro_for_platform("tiktok")


class EstimatorTests(unittest.TestCase):
    def test_estimate_script_seconds(self):
        # 25 words at 2.5 words/sec = 10 seconds.
        script = " ".join(["word"] * 25)
        self.assertEqual(estimate_script_seconds(script), 10.0)
        self.assertEqual(estimate_script_seconds(""), 0.0)

    def test_word_budgets(self):
        self.assertEqual(word_budget(15), 37)
        self.assertEqual(word_budget(30), 75)
        self.assertEqual(word_budget(45), 112)


class CaptionTimingTests(unittest.TestCase):
    def test_chunks_are_3_to_5_words_and_sum_to_duration(self):
        caption = ("This is TaskFlow your whole day planned "
                   "in seconds without the sticky notes")
        chunks = split_caption_timing(caption, 4.0)
        self.assertTrue(chunks)
        for chunk in chunks:
            self.assertLessEqual(len(chunk["text"].split()), 5)
        self.assertAlmostEqual(
            sum(c["end"] - c["start"] for c in chunks), 4.0, places=2)
        self.assertEqual(chunks[0]["start"], 0.0)
        self.assertEqual(chunks[-1]["end"], 4.0)
        # Chunks are contiguous and cover every word exactly once.
        for prev, nxt in zip(chunks, chunks[1:]):
            self.assertAlmostEqual(prev["end"], nxt["start"], places=2)
        self.assertEqual(" ".join(c["text"] for c in chunks), caption)

    def test_empty_caption_gives_no_chunks(self):
        self.assertEqual(split_caption_timing("", 4.0), [])
        self.assertEqual(split_caption_timing("   ", 4.0), [])

    def test_no_lonely_one_word_tail(self):
        chunks = split_caption_timing("one two three four five", 2.0)
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["text"], "one two three four five")


class ConfigValidationTests(unittest.TestCase):
    def test_valid_config_normalizes(self):
        config = valid_config()
        self.assertEqual(config["platform"], "instagram")
        self.assertEqual(config["total_seconds"], 6.5)  # 4 + 2.5 outro
        self.assertTrue(Path(config["segments"][0]["screenshot"]).is_file())

    def test_missing_product(self):
        with self.assertRaisesRegex(ConfigError, "product"):
            valid_config(product="  ")

    def test_bad_platform(self):
        with self.assertRaisesRegex(ConfigError, "platform"):
            valid_config(platform="tiktok")

    def test_bad_brand_color(self):
        with self.assertRaisesRegex(ConfigError, "brand_color"):
            valid_config(brand_color="lime")

    def test_empty_segments(self):
        with self.assertRaisesRegex(ConfigError, "segments"):
            valid_config(segments=[])

    def test_missing_screenshot_file(self):
        segments = [{"screenshot": "shots/nope.png", "headline": "H",
                     "caption": "C", "seconds": 4}]
        with self.assertRaisesRegex(ConfigError, "screenshot"):
            valid_config(segments=segments)

    def test_segment_seconds_out_of_range(self):
        for bad in (0, 0.5, 16, "four"):
            segments = [{"screenshot": "shots/shot1.png", "headline": "H",
                         "caption": "C", "seconds": bad}]
            with self.assertRaisesRegex(ConfigError, "seconds"):
                valid_config(segments=segments)

    def test_total_over_45_seconds_rejected(self):
        segments = [{"screenshot": "shots/shot1.png", "headline": "H",
                     "caption": "C", "seconds": 15}] * 3
        with self.assertRaisesRegex(ConfigError, "45"):
            valid_config(segments=segments)

    def test_missing_voice_file(self):
        with self.assertRaisesRegex(ConfigError, "voice_wav"):
            valid_config(voice_wav="no-such-voice.wav")

    def test_music_must_be_bool(self):
        with self.assertRaisesRegex(ConfigError, "music"):
            valid_config(music="yes")


class SkillFrontmatterTests(unittest.TestCase):
    def test_all_nine_skills_have_valid_frontmatter(self):
        self.assertEqual(len(SKILLS), 9)
        for name in SKILLS:
            path = ROOT / "skills" / name / "SKILL.md"
            self.assertTrue(path.is_file(), f"missing {path}")
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), name)
            frontmatter = text.split("---", 2)[1]
            self.assertIn(f"name: {name}", frontmatter)
            self.assertIn("description:", frontmatter)
            self.assertIn("Use when", frontmatter)
            # Every skill teaches numbered steps and guardrails.
            self.assertIn("## Guardrails", text, name)
            self.assertIn("## Output format", text, name)


class DemoConfigTests(unittest.TestCase):
    def test_demo_config_loads(self):
        config = load_config(ROOT / "examples" / "demo-config.json")
        self.assertEqual(config["product"], "TaskFlow")
        self.assertEqual(config["platform"], "instagram")
        self.assertLessEqual(config["total_seconds"], 45)
        self.assertEqual(len(config["segments"]), 4)
        for segment in config["segments"]:
            self.assertTrue(Path(segment["screenshot"]).is_file())


if __name__ == "__main__":
    unittest.main()
