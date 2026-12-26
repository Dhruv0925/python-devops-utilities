#!/usr/bin/env python3
"""Analyze a log file: count severity levels and show the most common messages.

Works with plain-text logs where each line contains a level keyword such as
ERROR, WARN/WARNING, INFO or DEBUG. Lines without a recognizable level are
counted as UNKNOWN.

Examples:
    python log_analyzer.py app.log
    python log_analyzer.py app.log --top 5
    python log_analyzer.py app.log --level ERROR
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

LEVELS = ("ERROR", "WARN", "INFO", "DEBUG")
LEVEL_PATTERN = re.compile(r"\b(ERROR|WARN|WARNING|INFO|DEBUG)\b", re.IGNORECASE)
# Strip timestamps, ids and numbers so similar messages group together.
NORMALIZE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}|\b\d+\b")


def normalize(message: str) -> str:
    """Replace timestamps and numbers with placeholders for grouping."""
    return NORMALIZE_PATTERN.sub("#", message).strip()


def analyze(lines: list[str]) -> tuple[Counter, Counter]:
    """Return (level counts, message counts) for the given log lines."""
    level_counts: Counter = Counter()
    message_counts: Counter = Counter()
    for line in lines:
        line = line.strip()
        if not line:
            continue
        match = LEVEL_PATTERN.search(line)
        level = match.group(1).upper() if match else "UNKNOWN"
        if level == "WARNING":
            level = "WARN"
        level_counts[level] += 1
        message_counts[(level, normalize(line))] += 1
    return level_counts, message_counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Summarize a log file by severity level.")
    parser.add_argument("logfile", help="Path to the log file")
    parser.add_argument("--top", type=int, default=10, help="How many top messages to show (default 10)")
    parser.add_argument("--level", choices=LEVELS, help="Only show top messages for this level")
    args = parser.parse_args(argv)

    path = Path(args.logfile)
    if not path.is_file():
        print(f"error: log file not found: {path}", file=sys.stderr)
        return 2

    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    level_counts, message_counts = analyze(lines)

    total = sum(level_counts.values())
    print(f"Total lines analyzed: {total}")
    for level in (*LEVELS, "UNKNOWN"):
        if level_counts[level]:
            print(f"  {level:<8} {level_counts[level]}")

    print(f"\nTop {args.top} messages" + (f" ({args.level})" if args.level else "") + ":")
    shown = 0
    for (level, message), count in message_counts.most_common():
        if args.level and level != args.level:
            continue
        print(f"  [{count:>5}] {level:<5} {message[:120]}")
        shown += 1
        if shown >= args.top:
            break

    # Non-zero exit if errors were found, handy in CI log checks.
    return 1 if level_counts["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
