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
