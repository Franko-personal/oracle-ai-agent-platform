from fastapi.testclient import TestClient
from api import app
from log_analyzer import parse_line

client = TestClient(app)

with open("logs/app.log", encoding="utf-8") as log_file:
    lines = log_file.readlines()  # list with lines


def test_analyze_real_log():
    response = client.post("/analyze", json={"lines": lines})
    assert response.status_code == 200
    assert response.json()["total"] == 2043
    assert response.json()["valid"] == 2000
    assert response.json()["invalid"] == 43


def test_analyze_only_invalid_lines():
    response = client.post("/analyze", json={"lines": ["Hello"]})
    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["valid"] == 0
    assert response.json()["invalid"] == 1


def test_analyze_empty_lines():
    response = client.post("/analyze", json={"lines": []})
    assert response.status_code == 422


def test_analyze_hourly_stats():
    data = [
        "2027-01-04T10:15:02 ERROR POST /ask 503 3200ms",
        "2027-01-04T10:20:00 ERROR GET /routes 500 40ms",
        "2027-01-04T11:00:00 INFO GET /health 200 9ms",
    ]
    response = client.post("/analyze", json={"lines": data})
    assert response.status_code == 200
    assert response.json()["requests_by_hour"] == {"10": 2, "11": 1}
    assert response.json()["errors_by_hour"] == {"10": 2}
    assert response.json()["slow_by_hour"] == {"10": 1}
    assert response.json()["slow_by_status"] == {"503": 1}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
