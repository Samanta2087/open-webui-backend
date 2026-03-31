import uuid
import time
import json
from sqlalchemy import Column, String, Float, Text, Boolean, Integer
from database import Base


class Chat(Base):
    __tablename__ = "chats"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, nullable=False, index=True)
    title = Column(String, default="New Chat")
    chat = Column(Text, default="{}")  # JSON: full chat data with messages
    folder_id = Column(String, nullable=True, index=True)
    pinned = Column(Boolean, default=False)
    share_id = Column(String, nullable=True, unique=True)
    archived = Column(Boolean, default=False)
    created_at = Column(Float, default=lambda: time.time())
    updated_at = Column(Float, default=lambda: time.time(), onupdate=lambda: time.time())

    def to_dict(self):
        chat_data = {}
        try:
            chat_data = json.loads(self.chat) if self.chat else {}
        except (json.JSONDecodeError, TypeError):
            chat_data = {}

        return {
            "id": self.id,
            "user_id": self.user_id,
            "title": self.title,
            "chat": chat_data,
            "folder_id": self.folder_id,
            "pinned": self.pinned or False,
            "share_id": self.share_id,
            "archived": self.archived or False,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    def to_list_item(self):
        return {
            "id": self.id,
            "title": self.title,
            "folder_id": self.folder_id,
            "pinned": self.pinned or False,
            "archived": self.archived or False,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
