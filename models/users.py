import uuid
import time
from sqlalchemy import Column, String, Float, Boolean, Text
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    role = Column(String, default="user")  # admin, user, pending
    profile_image_url = Column(String, default="/user.png")
    api_key = Column(String, nullable=True, unique=True)
    settings = Column(Text, nullable=True)  # JSON string
    info = Column(Text, nullable=True)  # JSON string
    created_at = Column(Float, default=lambda: time.time())
    updated_at = Column(Float, default=lambda: time.time(), onupdate=lambda: time.time())
    last_active_at = Column(Float, default=lambda: time.time())

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "profile_image_url": self.profile_image_url,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "last_active_at": self.last_active_at,
        }
