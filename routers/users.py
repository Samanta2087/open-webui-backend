"""
Users Router
Handles user profile and settings management.
"""
import time
import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from models.users import User
from utils.auth import get_current_user

router = APIRouter()


# ─── Schemas ───

class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    profile_image_url: Optional[str] = None


class UpdateSettingsRequest(BaseModel):
    settings: dict


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    profile_image_url: str
    created_at: float
    updated_at: float
    last_active_at: float


# ─── Endpoints ───

@router.get("/me", response_model=UserResponse)
async def get_user_profile(user: User = Depends(get_current_user)):
    """Get current user profile."""
    return UserResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
        profile_image_url=user.profile_image_url,
        created_at=user.created_at,
        updated_at=user.updated_at,
        last_active_at=user.last_active_at,
    )


@router.post("/me/update", response_model=UserResponse)
async def update_user_profile(
    form: UpdateProfileRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update user profile (name, avatar)."""
    if form.name is not None:
        user.name = form.name
    if form.profile_image_url is not None:
        user.profile_image_url = form.profile_image_url

    user.updated_at = time.time()
    db.commit()
    db.refresh(user)

    return UserResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
        profile_image_url=user.profile_image_url,
        created_at=user.created_at,
        updated_at=user.updated_at,
        last_active_at=user.last_active_at,
    )


@router.get("/me/settings")
async def get_user_settings(user: User = Depends(get_current_user)):
    """Get user settings."""
    settings = {}
    if user.settings:
        try:
            settings = json.loads(user.settings)
        except (json.JSONDecodeError, TypeError):
            settings = {}
    return {"settings": settings}


@router.post("/me/settings")
async def update_user_settings(
    form: UpdateSettingsRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update user settings."""
    user.settings = json.dumps(form.settings)
    user.updated_at = time.time()
    db.commit()
    return {"settings": form.settings}
