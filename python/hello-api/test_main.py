from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "You are home"}


def test_say_hello():
    response = client.get("/hello")
    assert response.status_code == 200
    assert response.json() == {"message": "Hi"}


def test_say_hello_name():
    response = client.get("/hello/Franko")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello Franko"}


def test_square_number():
    response = client.get("/square/4")
    assert response.status_code == 200
    assert response.json() == {"number": 4, "square": 16}


def test_square_number_rejects_string():
    response = client.get("/square/ab")
    assert response.status_code == 422


def test_stats():
    response = client.post("/stats", json={"times": [10, 30, 20]})
    assert response.status_code == 200
    assert response.json() == {"total": 3, "average": 20}


def test_stats_rejects_empty_list():
    response = client.post("/stats", json={"times": []})
    assert response.status_code == 422


def test_create_order():
    response = client.post("/order", json={"dish": "pizza", "quantity": 3})
    assert response.status_code == 200
    assert response.json() == {"message": "3 x pizza"}


def test_create_order_rejects_zero_quantity():
    response = client.post("/order", json={"dish": "pizza", "quantity": 0})
    assert response.status_code == 422


def test_create_order_rejects_empty_dish():
    response = client.post("/order", json={"dish": "", "quantity": 3})
    assert response.status_code == 422
