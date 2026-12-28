#!/usr/bin/env python3
"""Script timing helper for ReelForge.

    python3 tools/estimate.py "Your spoken script here"
    python3 tools/estimate.py --budget 30
    python3 tools/estimate.py --captions "Caption text" --seconds 4
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_reel import (  # noqa: E402
    estimate_script_seconds,
    split_caption_timing,
    word_budget,
)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", nargs="?", help="spoken script text")
    parser.add_argument("--budget", type=float, metavar="SECONDS",
                        help="show how many words fit in SECONDS")
    parser.add_argument("--captions", metavar="TEXT",
                        help="split TEXT into timed caption chunks")
    parser.add_argument("--seconds", type=float, default=4.0,
                        help="segment duration for --captions (default 4)")
    args = parser.parse_args(argv)

    if args.budget:
        print(f"{args.budget:g}s at ~2.5 words/sec = "
              f"about {word_budget(args.budget)} words")
        return 0
    if args.captions:
        for chunk in split_caption_timing(args.captions, args.seconds):
            print(f"{chunk['start']:5.2f}s - {chunk['end']:5.2f}s  "
                  f"{chunk['text']}")
        return 0
    if args.script:
        words = len(args.script.split())
        print(f"{words} words at ~2.5 words/sec = "
              f"about {estimate_script_seconds(args.script):g}s")
        return 0
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
