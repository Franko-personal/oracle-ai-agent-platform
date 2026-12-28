import sys
import math  # math.ceil() rounds a number up, e.g math.ceil(4.2)=5
from typing import Any
from dataclasses import dataclass
@dataclass
class LogRecord:
    hour: str
    level: str
    method: str
    path: str
    status: str
    duration: int

# Returns the p-th percentile of a list of numbers (p=50 is the median)
def percentile(times: list[int], p: int) -> int:
    ordered = sorted(times)  # sorted copy, the original list stays unchanged
    position = math.ceil(p / 100 * len(ordered))  # position counting from 1
    return ordered[position - 1]  # Python counts from 0


# Parse (cleaning) function  . Returns None if line is invalid
def parse_line(line: str) -> LogRecord | None:
    parts = line.split()
    if len(parts) != 6:
        return None
    try:
        duration = int(parts[-1].removesuffix('ms'))
    except ValueError:
        return None
    return LogRecord(hour=parts[0][11:13], level=parts[1], method=parts[2], path=parts[3],status=parts[4], duration=duration)


# Calculating necessary  information
def aggregate(records: list[LogRecord]) -> dict[str, dict[str, Any]]:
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
    return {"counts": counts, "durations": durations, "totals": totals, "errors": errors, "slow_by_hour": slow_by_hour,
            "slow_by_status": slow_by_status}


def report(total: int, records: list[LogRecord], result: dict[str, dict[str, Any]]) -> None:
    print(f"Total lines:   {total}")
    print(f"Valid lines:   {len(records)}")
    print(f"Invalid lines: {total - len(records)}")
    print(f"Levels: {result["counts"]}")

    # Statistics per path
    print("\nPer path:")
    for path, times in result["durations"].items():
        average = sum(times) / len(times)
        print(f"{path}: count={len(times)} avg={average:.1f}ms "
              f"p50={percentile(times, 50)}ms p95={percentile(times, 95)}ms")

    # Error rate per hour (.1f = one decimal digit)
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


def main(log: str) -> None:
    # ---------- 1. Read the file and collect the data ----------
    with open(log, encoding="utf-8") as log_file:  # "with" closes the file automatically when the block ends
        total = 0  # all lines in the file
        records = []  # all valid records
        for line in log_file:
            total += 1
            record = parse_line(line)
            if record is not None:
                records.append(record)

    # ------------- 2. Retrieve the required information -------------------------
    result = aggregate(records)

    # ---------- 3. Print the report ----------

    report(total, records, result)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            main(sys.argv[1])
        except FileNotFoundError as e:
            print(f"File not found: {sys.argv[1]}")
    else:
        print("Usage: python log_analyzer.py log_file")
