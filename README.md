# python-devops-utilities

Small Python utilities for everyday DevOps and support work. Standard
library only at runtime — copy a script to a server and run it, no installs
needed. Each script is a proper CLI with `--help` and uses exit codes so it
can be dropped into CI jobs, cron or Task Scheduler.

## Utilities

### log_analyzer.py
Summarizes a log file: counts per severity level and the most common
messages (timestamps and numbers are normalized so similar lines group
together). Exits 1 if any ERROR lines are found.

```bash
python log_analyzer.py app.log
python log_analyzer.py app.log --top 5 --level ERROR
```

### health_check.py
Checks that URLs return HTTP 200, reports latency, supports retries.
Exits 0 only when every URL is healthy — built for deployment smoke tests.

```bash
python health_check.py https://example.com/health
python health_check.py --file urls.txt --timeout 5 --retries 3
```

### disk_usage_alert.py
Reports disk usage for one or more paths and alerts (exit 1) when usage
crosses a threshold. Works on Linux and Windows paths.

```bash
python disk_usage_alert.py --threshold 85 / /var/log
python disk_usage_alert.py --threshold 90 C:\ D:\
```

## Requirements

- Python 3.10+
- Nothing else for running the scripts
- `pytest` for the tests (`pip install -r requirements.txt`)

## Tests

```bash
pytest
```
