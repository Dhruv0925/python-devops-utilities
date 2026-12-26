"""Tests for the DevOps utilities. Run with: pytest"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from disk_usage_alert import get_usage
from health_check import check_url
from log_analyzer import analyze, normalize


def test_normalize_replaces_timestamps_and_numbers():
    line = "2026-01-01 10:00:00 ERROR request 12345 failed after 3 retries"
    assert normalize(line) == "# ERROR request # failed after # retries"


def test_analyze_counts_levels():
    lines = [
        "2026-01-01 INFO service started",
        "2026-01-01 WARNING disk almost full",
        "2026-01-01 ERROR connection refused",
        "2026-01-01 ERROR connection refused",
        "a line with no level",
    ]
    level_counts, _ = analyze(lines)
    assert level_counts["INFO"] == 1
    assert level_counts["WARN"] == 1
    assert level_counts["ERROR"] == 2
    assert level_counts["UNKNOWN"] == 1


def test_analyze_groups_similar_messages():
    lines = [
        "ERROR timeout after 30 seconds",
        "ERROR timeout after 45 seconds",
    ]
    _, message_counts = analyze(lines)
    assert message_counts[("ERROR", "ERROR timeout after # seconds")] == 2


def test_disk_usage_percent_is_sane(tmp_path):
    usage = get_usage(str(tmp_path))
    assert 0 <= usage.percent_used <= 100
    assert usage.total_gb > 0


def test_health_check_unreachable_url_fails():
    result = check_url("http://127.0.0.1:9/", timeout=2)
    assert not result.ok
