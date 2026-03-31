"""
Chats Router
CRUD operations for chat conversations.
"""
import uuid
import time
import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from models.chats import Chat
from models.users import User
from utils.auth import get_current_user

router = APIRouter()


# ─── Schemas ───

class CreateChatRequest(BaseModel):
    title: str = "New Chat"
    chat: dict = {}


class UpdateChatRequest(BaseModel):
    title: Optional[str] = None
    chat: Optional[dict] = None
    pinned: Optional[bool] = None
    archived: Optional[bool] = None
    folder_id: Optional[str] = None


class ChatResponse(BaseModel):
    id: str
    user_id: str
    title: str
    chat: dict
    folder_id: Optional[str]
    pinned: bool
    share_id: Optional[str]
    archived: bool
    created_at: float
    updated_at: float


class ChatListItem(BaseModel):
    id: str
    title: str
    folder_id: Optional[str]
    pinned: bool
    archived: bool
    created_at: float
    updated_at: float


# ─── Endpoints ───

@router.get("/", response_model=List[ChatListItem])
async def list_chats(
    skip: int = 0,
    limit: int = 50,
    archived: bool = False,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all chats for the current user."""
    query = (
        db.query(Chat)
        .filter(Chat.user_id == user.id)
        .filter(Chat.archived == archived)
        .order_by(Chat.updated_at.desc())
        .offset(skip)
        .limit(limit)
    )
    chats = query.all()
    return [
        ChatListItem(**chat.to_list_item())
        for chat in chats
    ]


@router.post("/new", response_model=ChatResponse)
async def create_chat(
    form: CreateChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new chat."""
    chat_id = str(uuid.uuid4())
    now = time.time()

    chat = Chat(
        id=chat_id,
        user_id=user.id,
        title=form.title,
        chat=json.dumps(form.chat),
        created_at=now,
        updated_at=now,
    )
    db.add(chat)
    db.commit()
    db.refresh(chat)

    return ChatResponse(**chat.to_dict())


@router.get("/{chat_id}", response_model=ChatResponse)
async def get_chat(
    chat_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific chat by ID."""
    chat = (
        db.query(Chat)
        .filter(Chat.id == chat_id, Chat.user_id == user.id)
        .first()
    )
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found",
        )
    return ChatResponse(**chat.to_dict())


@router.post("/{chat_id}", response_model=ChatResponse)
async def update_chat(
    chat_id: str,
    form: UpdateChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update an existing chat."""
    chat = (
        db.query(Chat)
        .filter(Chat.id == chat_id, Chat.user_id == user.id)
        .first()
    )
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found",
        )

    if form.title is not None:
        chat.title = form.title
    if form.chat is not None:
        chat.chat = json.dumps(form.chat)
    if form.pinned is not None:
        chat.pinned = form.pinned
    if form.archived is not None:
        chat.archived = form.archived
    if form.folder_id is not None:
        chat.folder_id = form.folder_id

    chat.updated_at = time.time()
    db.commit()
    db.refresh(chat)

    return ChatResponse(**chat.to_dict())


@router.delete("/{chat_id}")
async def delete_chat(
    chat_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a chat."""
    chat = (
        db.query(Chat)
        .filter(Chat.id == chat_id, Chat.user_id == user.id)
        .first()
    )
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat not found",
        )

    db.delete(chat)
    db.commit()

    return {"status": "ok", "message": "Chat deleted"}


@router.delete("/")
async def delete_all_chats(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete all chats for the current user."""
    db.query(Chat).filter(Chat.user_id == user.id).delete()
    db.commit()
    return {"status": "ok", "message": "All chats deleted"}
