"""Web page and HTTP API for Aegis."""

from datetime import date
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4

import httpx
import ollama
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator, model_validator
from agent import run_agent
from database import (
    create_order, get_messages, get_order, list_requests, review_request,
    save_exchange, update_shipment,
)

app = FastAPI(
    title="Aegis Shop Support",
    description="Shop support for order tracking, returns, and change requests.",
    version="1.2.0",
)
WEB_ROOT = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=WEB_ROOT), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000, description="A support question")
    conversation_id: UUID | None = None

    @field_validator("message")
    @classmethod
    def normalize_message(cls, value: str) -> str:
        message = value.strip()
        if not message:
            raise ValueError("Message cannot be blank")
        return message


class ReviewRequest(BaseModel):
    status: Literal["Approved", "Rejected"]


class Shipment(BaseModel):
    status: Literal["Processing", "Preparing", "In transit", "Delivered"]
    estimated_delivery: date | None = None
    delivered_on: date | None = None
    tracking: str | None = None

    @model_validator(mode="after")
    def check_delivery_date(self):
        if self.status == "Delivered" and self.delivered_on is None:
            raise ValueError("Delivered orders need a delivery date")
        if self.status != "Delivered" and self.delivered_on is not None:
            raise ValueError("Only delivered orders can have a delivery date")
        return self


class OrderCreate(Shipment):
    order_id: str = Field(min_length=1, max_length=50)
    customer: str = Field(min_length=1, max_length=100)
    items: list[str] = Field(min_length=1)
    placed: date


@app.get("/", tags=["meta"])
def home():
    return FileResponse(WEB_ROOT / "index.html")


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


@app.post("/orders", status_code=201, tags=["orders"])
def add_order(order: OrderCreate):
    record = create_order(order.model_dump(mode="json"))
    if record is None:
        raise HTTPException(status_code=409, detail="Order already exists")
    return record


@app.get("/orders/{order_id}", tags=["orders"])
def read_order(order_id: str):
    record = get_order(order_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return record


@app.put("/orders/{order_id}/shipment", tags=["orders"])
def change_shipment(order_id: str, shipment: Shipment):
    record = update_shipment(order_id, shipment.model_dump(mode="json"))
    if record is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return record


@app.post("/chat", tags=["assistant"])
def chat(request: ChatRequest):
    conversation_id = str(request.conversation_id or uuid4())
    history = get_messages(conversation_id)
    try:
        response = run_agent(request.message, history) or "The assistant returned an empty response."
    except (ollama.ResponseError, httpx.HTTPError) as exc:
        raise HTTPException(status_code=503, detail="The local model is unavailable. Check Ollama and try again.") from exc
    save_exchange(conversation_id, request.message, response)
    return {"response": response, "conversation_id": conversation_id}


@app.get("/conversations/{conversation_id}", tags=["assistant"])
def conversation_history(conversation_id: UUID):
    return {"messages": get_messages(str(conversation_id), limit=100)}


@app.get("/requests", tags=["requests"])
def requests():
    return {"requests": list_requests()}


@app.patch("/requests/{request_id}", tags=["requests"])
def review(request_id: str, request: ReviewRequest):
    record = review_request(request_id, request.status)
    if record is None:
        raise HTTPException(status_code=404, detail="Request not found")
    return record

