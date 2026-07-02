"""Pydantic models for chat data."""

from pydantic import BaseModel
from typing import Optional


class ChatMessage(BaseModel):
    """A single chat message."""
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    """Request for AI chat."""
    message: str
    syllabus_id: Optional[str] = None
    plan_id: Optional[str] = None
    history: list[ChatMessage] = []


class ChatResponse(BaseModel):
    """Response from AI chat."""
    message: str
    suggestions: list[str] = []
