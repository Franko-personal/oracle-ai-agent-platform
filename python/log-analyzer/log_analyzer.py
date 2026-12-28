"""Log analyzer: reads a log file and prints traffic, error and latency statistics.

Usage:
    python log_analyzer.py <log_file>

Expected line format (6 space-separated parts):
    2027-01-04T08:00:50 INFO GET /health 200 10ms
"""
# Standard library
import math
import sys
from typing import Any

# Third-party packages (see requirements.txt)
from pydantic import BaseModel, ValidationError


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------
class LogRecord(BaseModel):
    """One valid log line. pydantic checks the field types at runtime."""

    hour: str
    level: str
    method: str
    path: str
    status: str
    duration: int  # milliseconds; a numeric string such as "10" becomes 10


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def percentile(times: list[int], p: int) -> int:
    """Return the p-th percentile of a list of numbers (p=50 is the median)."""
    ordered = sorted(times)  # sorted copy, the original list stays unchanged
    position = math.ceil(p / 100 * len(ordered))  # position counting from 1
    return ordered[position - 1]  # Python counts from 0


def parse_line(line: str) -> LogRecord | None:
    """Turn a raw line into a LogRecord. Return None if the line is invalid."""
    parts = line.split()
    if len(parts) != 6:
        return None
    try:
        return LogRecord(
            hour=parts[0][11:13],
            level=parts[1],
            method=parts[2],
            path=parts[3],
            status=parts[4],
            duration=parts[5].removesuffix("ms"),
        )
    except ValidationError:
        return None


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------
def aggregate(records: list[LogRecord]) -> dict[str, dict[str, Any]]:
    """Collect all the statistics in a single pass over the records."""
    counts = {}  # number of lines per level (INFO, WARNING, ERROR)
    durations = {}  # path -> list of all its durations
    totals = {}  # number of requests per hour
    errors = {}  # number of 5xx (server) errors per hour
    slow_by_hour = {}  # requests over 3000ms per hour
    slow_by_status = {}  # requests over 3000ms per status code

    for record in records:
        if record.path not in durations:
            durations[record.path] = []
        durations[record.path].append(record.duration)

        # .get(key, 0) gives 0 when the key does not exist yet
        counts[record.level] = counts.get(record.level, 0) + 1
        totals[record.hour] = totals.get(record.hour, 0) + 1

        # Status starting with "5" means a server error
        if record.status[0] == "5":
            errors[record.hour] = errors.get(record.hour, 0) + 1

        # Slow requests: when did they happen, and with which status?
        if record.duration > 3000:
            slow_by_hour[record.hour] = slow_by_hour.get(record.hour, 0) + 1
            slow_by_status[record.status] = slow_by_status.get(record.status, 0) + 1

    return {
        "counts": counts,
        "durations": durations,
        "totals": totals,
        "errors": errors,
        "slow_by_hour": slow_by_hour,
        "slow_by_status": slow_by_status,
    }


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------
def report(total: int, records: list[LogRecord], result: dict[str, dict[str, Any]]) -> None:
    """Print the results of aggregate() in a readable form."""
    print(f"Total lines:   {total}")
    print(f"Valid lines:   {len(records)}")
    print(f"Invalid lines: {total - len(records)}")
    print(f"Levels: {result['counts']}")

    print("\nPer path:")
    for path, times in result["durations"].items():
        average = sum(times) / len(times)
        print(f"{path}: count={len(times)} avg={average:.1f}ms "
              f"p50={percentile(times, 50)}ms p95={percentile(times, 95)}ms")

    print("\nPer hour:")
    for hour, count in result["totals"].items():
        failed = result["errors"].get(hour, 0)  # 0 if that hour had no errors
        print(f"{hour}: total={count} errors={failed} ({failed / count * 100:.1f}%)")

    print("\nRequests over 3000ms, per hour:")
    for hour, count in result["slow_by_hour"].items():
        print(f"{hour}: {count}")

    print("\nRequests over 3000ms, per status:")
    for status, count in result["slow_by_status"].items():
        print(f"status {status}: {count}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def main(log: str) -> None:
    """Read the file, analyze the valid lines and print the report."""
    total = 0  # all lines in the file
    records = []  # all valid records

    with open(log, encoding="utf-8") as log_file:  # closed automatically
        for line in log_file:
            total += 1
            record = parse_line(line)
            if record is not None:
                records.append(record)

    report(total, records, aggregate(records))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            main(sys.argv[1])
        except FileNotFoundError:
            print(f"File not found: {sys.argv[1]}")
    else:
        print("Usage: python log_analyzer.py log_file")
