from fastapi import FastAPI
from pydantic import BaseModel ,Field

app = FastAPI()


class Order(BaseModel):
    dish: str = Field(min_length=1)
    quantity: int = Field(ge=1)


class Stats(BaseModel):
    times: list[int] = Field(min_length=1)


@app.post("/stats")
def get_stats(stats: Stats) -> dict[str, float | int]:
    return {"total": len(stats.times), "average": sum(stats.times) / len(stats.times)}


@app.post("/order")
def create_order(order: Order) -> dict[str, str]:
    return {"message": f"{order.quantity} x {order.dish}"}


@app.get("/hello")
def say_hello() -> dict[str, str]:
    return {"message": "Hi"}


@app.get("/hello/{name}")
def say_hello_name(name: str) -> dict[str, str]:
    return {"message": f"Hello {name}"}


@app.get("/square/{number}")
def square(number: int) -> dict[str, int]:
    return {"number": number, "square": number ** 2}


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "You are home"}
