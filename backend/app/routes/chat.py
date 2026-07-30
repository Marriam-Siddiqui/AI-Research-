import json
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.database import Conversation, Message
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ConversationDetail,
    ConversationOut,
    MessageOut,
    ToolCallInfo,
)
from app.services.agent import AgentService, generate_title

router = APIRouter(prefix="/api", tags=["chat"])


def _parse_tool_calls(raw: str | None) -> list[ToolCallInfo] | None:
    if not raw:
        return None
    try:
        data = json.loads(raw)
        return [ToolCallInfo(**item) for item in data]
    except (json.JSONDecodeError, TypeError):
        return None


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    if request.conversation_id:
        result = await db.execute(
            select(Conversation).where(Conversation.id == request.conversation_id)
        )
        conversation = result.scalar_one_or_none()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

        message_result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conversation.id)
            .order_by(Message.created_at.asc())
        )
        existing_messages = message_result.scalars().all()
    else:
        conversation = Conversation(title=generate_title(request.message))
        db.add(conversation)
        await db.flush()
        existing_messages = []

    history = [
        {"role": msg.role, "content": msg.content}
        for msg in existing_messages
        if msg.role in ("user", "assistant")
    ]

    user_msg = Message(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
    )
    db.add(user_msg)

    try:
        agent = AgentService()
        reply, tool_calls = await agent.run(request.message, history)
    except ValueError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Agent error: {exc}"
        ) from exc

    tool_calls_json = (
        json.dumps([tc.model_dump() for tc in tool_calls]) if tool_calls else None
    )

    assistant_msg = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=reply,
        tool_calls=tool_calls_json,
    )
    db.add(assistant_msg)

    if conversation.title == "New conversation" or not existing_messages:
        conversation.title = generate_title(request.message)

    await db.commit()

    return ChatResponse(
        conversation_id=conversation.id,
        reply=reply,
        tool_calls=tool_calls,
        title=conversation.title,
    )


@router.get("/conversations", response_model=list[ConversationOut])
async def list_conversations(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(
            Conversation,
            func.count(Message.id).label("message_count"),
        )
        .outerjoin(Message)
        .group_by(Conversation.id)
        .order_by(Conversation.updated_at.desc())
    )
    rows = result.all()
    return [
        ConversationOut(
            id=conv.id,
            title=conv.title,
            created_at=conv.created_at.isoformat(),
            updated_at=conv.updated_at.isoformat(),
            message_count=count,
        )
        for conv, count in rows
    ]


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(
    conversation_id: UUID, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    message_result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc())
    )
    messages = [
        MessageOut(
            id=msg.id,
            role=msg.role,
            content=msg.content,
            tool_calls=_parse_tool_calls(msg.tool_calls),
            created_at=msg.created_at.isoformat(),
        )
        for msg in message_result.scalars().all()
    ]

    return ConversationDetail(
        id=conversation.id,
        title=conversation.title,
        messages=messages,
    )


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: UUID, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    await db.delete(conversation)
    await db.commit()
    return {"status": "deleted"}
