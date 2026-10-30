"""OpenAI-compatible chat completions API for the trained model."""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
import torch
import os

app = FastAPI()

MODEL_PATH = os.environ.get("MODEL_PATH", "checkpoints/sft_nemotron/last.pt")


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = "littlemachines/v0"
    messages: List[ChatMessage]
    max_tokens: int = 2048
    temperature: float = 0.7
    top_p: float = 0.95


class ChatChoice(BaseModel):
    message: ChatMessage
    finish_reason: str = "stop"


class ChatCompletionResponse(BaseModel):
    id: str = "chatcmpl-0"
    object: str = "chat.completion"
    model: str = "littlemachines/v0"
    choices: List[ChatChoice]


@app.post("/v1/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(req: ChatCompletionRequest):
    # TODO: load model and tokenizer, generate response
    # This is a placeholder — actual implementation requires Phase 3
    return ChatCompletionResponse(
        choices=[ChatChoice(message=ChatMessage(
            role="assistant",
            content="Model not yet loaded. Complete Phase 3 training first."
        ))]
    )
