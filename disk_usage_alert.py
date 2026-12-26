#!/usr/bin/env python3
"""Check disk usage and alert when it crosses a threshold.

Prints usage for the given paths (defaults to the root filesystem) and
exits 1 if any path is at or above the threshold, so it can be wired into
cron, Task Scheduler or a CI job.

Examples:
    python disk_usage_alert.py
    python disk_usage_alert.py --threshold 85 / /var/log
    python disk_usage_alert.py --threshold 90 C:\\ D:\\
"""

import argparse
import shutil
import sys
from dataclasses import dataclass


@dataclass
class DiskUsage:
    path: str
    total_gb: float
    used_gb: float
    free_gb: float
    percent_used: float


def get_usage(path: str) -> DiskUsage:
    """Return disk usage figures for the filesystem containing path."""
    usage = shutil.disk_usage(path)
    gb = 1024 ** 3
    percent = (usage.used / usage.total) * 100 if usage.total else 0.0
    return DiskUsage(
        path=path,
        total_gb=usage.total / gb,
        used_gb=usage.used / gb,
        free_gb=usage.free / gb,
        percent_used=percent,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Alert when disk usage crosses a threshold.")
    parser.add_argument("paths", nargs="*", default=["/"], help="Paths to check (default: /)")
    parser.add_argument("--threshold", type=float, default=90.0,
                        help="Alert threshold in percent (default 90)")
    args = parser.parse_args(argv)

    breached = False
    for path in args.paths:
        try:
            usage = get_usage(path)
        except OSError as exc:
            print(f"ERROR {path}: {exc}", file=sys.stderr)
            breached = True
            continue

        status = "ALERT" if usage.percent_used >= args.threshold else "OK   "
        if usage.percent_used >= args.threshold:
            breached = True
        print(
            f"{status} {usage.path:<12} {usage.percent_used:5.1f}% used "
            f"({usage.used_gb:.1f} GB of {usage.total_gb:.1f} GB, {usage.free_gb:.1f} GB free)"
        )

    if breached:
        print(f"\nOne or more disks are at or above {args.threshold:.0f}% usage.", file=sys.stderr)
    return 1 if breached else 0


if __name__ == "__main__":
    sys.exit(main())
