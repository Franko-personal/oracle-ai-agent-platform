from fastapi import FastAPI
from pydantic import BaseModel, Field

from log_analyzer import parse_line, aggregate

app = FastAPI()


class LogInput(BaseModel):
    lines: list[str] = Field(min_length=1)


class LogSummary(BaseModel):
    total: int
    valid: int
    invalid: int
    levels: dict[str, int]
    requests_by_hour: dict[str, int]
    errors_by_hour: dict[str, int]
    slow_by_hour: dict[str, int]
    slow_by_status: dict[str, int]


@app.post("/analyze")
def analyzer(log: LogInput) -> LogSummary:
    records = []
    for line in log.lines:
        record = parse_line(line)
        if record is not None:
            records.append(record)
    result = aggregate(records)

    return LogSummary(total=len(log.lines), valid=len(records), invalid=len(log.lines) - len(records),
                      levels=result["counts"], requests_by_hour=result["totals"], errors_by_hour=result["errors"],
                      slow_by_hour=result["slow_by_hour"], slow_by_status=result["slow_by_status"])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
