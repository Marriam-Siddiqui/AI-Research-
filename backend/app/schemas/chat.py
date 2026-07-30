import json
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=8000)
    conversation_id: UUID | None = None


class ToolCallInfo(BaseModel):
    name: str
    arguments: dict[str, Any]
    result: str


class ChatResponse(BaseModel):
    conversation_id: UUID
    reply: str
    tool_calls: list[ToolCallInfo] = []
    title: str | None = None


class MessageOut(BaseModel):
    id: UUID
    role: str
    content: str
    tool_calls: list[ToolCallInfo] | None = None
    created_at: str

    model_config = {"from_attributes": True}


class ConversationOut(BaseModel):
    id: UUID
    title: str
    created_at: str
    updated_at: str
    message_count: int = 0

    model_config = {"from_attributes": True}


class ConversationDetail(BaseModel):
    id: UUID
    title: str
    messages: list[MessageOut]
