#!/usr/bin/env python3
"""Check that one or more URLs are reachable and responding with HTTP 200.

Designed for CI smoke tests and simple uptime checks: exits 0 when every
URL is healthy, 1 when any check fails.

Examples:
    python health_check.py https://example.com
    python health_check.py https://example.com/health https://example.com/api --timeout 5
    python health_check.py --file urls.txt --retries 3
"""

import argparse
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CheckResult:
    url: str
    ok: bool
    status: int | None
    latency_ms: float | None
    error: str | None = None


def check_url(url: str, timeout: float = 10.0) -> CheckResult:
    """Send a GET request and report status and latency."""
    request = urllib.request.Request(url, headers={"User-Agent": "health-check/1.0"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            latency = (time.perf_counter() - start) * 1000
            return CheckResult(url, response.status == 200, response.status, latency)
    except urllib.error.HTTPError as exc:
        latency = (time.perf_counter() - start) * 1000
        return CheckResult(url, False, exc.code, latency, str(exc.reason))
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return CheckResult(url, False, None, None, str(exc))


def check_with_retries(url: str, timeout: float, retries: int, delay: float = 2.0) -> CheckResult:
    """Retry a failing check a few times before giving up."""
    result = check_url(url, timeout)
    attempt = 1
    while not result.ok and attempt < retries:
        time.sleep(delay)
        result = check_url(url, timeout)
        attempt += 1
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HTTP health check for one or more URLs.")
    parser.add_argument("urls", nargs="*", help="URLs to check")
    parser.add_argument("--file", help="Text file with one URL per line")
    parser.add_argument("--timeout", type=float, default=10.0, help="Per-request timeout in seconds")
    parser.add_argument("--retries", type=int, default=1, help="Attempts per URL before failing")
    args = parser.parse_args(argv)

    urls = list(args.urls)
    if args.file:
        urls += [
            line.strip()
            for line in Path(args.file).read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
    if not urls:
        parser.error("provide at least one URL or --file")

    all_ok = True
    for url in urls:
        result = check_with_retries(url, args.timeout, args.retries)
        if result.ok:
            print(f"OK    {url}  status={result.status}  {result.latency_ms:.0f} ms")
        else:
            all_ok = False
            detail = f"status={result.status}" if result.status else f"error={result.error}"
            print(f"FAIL  {url}  {detail}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
