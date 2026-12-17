"""Web page and HTTP API for Aegis."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from agent import run_agent

app = FastAPI(
    title="Aegis Operations Agent",
    description="A local-first AI operations agent with order lookup and safe arithmetic tools.",
    version="1.0.0",
)
WEB_ROOT = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=WEB_ROOT), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000, description="A support question")

    @field_validator("message")
    @classmethod
    def normalize_message(cls, value: str) -> str:
        message = value.strip()
        if not message:
            raise ValueError("Message cannot be blank")
        return message


@app.get("/", tags=["meta"])
def home():
    return FileResponse(WEB_ROOT / "index.html")


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


@app.post("/chat", tags=["assistant"])
def chat(request: ChatRequest):
    return {"response": run_agent(request.message.strip())}

