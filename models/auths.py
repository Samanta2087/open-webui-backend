import uuid
import time
from sqlalchemy import Column, String, Float, Text, ForeignKey
from database import Base


class Auth(Base):
    __tablename__ = "auths"

    id = Column(String, ForeignKey("users.id"), primary_key=True)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    active = Column(String, default="true")
    created_at = Column(Float, default=lambda: time.time())
    updated_at = Column(Float, default=lambda: time.time(), onupdate=lambda: time.time())
