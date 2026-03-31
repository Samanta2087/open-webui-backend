"""
Authentication Router
Handles signup, signin, and token management.
"""
import uuid
import time
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from config import ENABLE_SIGNUP, DEFAULT_USER_ROLE
from database import get_db
from models.auths import Auth
from models.users import User
from utils.auth import (
    get_password_hash,
    verify_password,
    create_token,
    get_current_user,
)

router = APIRouter()


# ─── Schemas ───

class SignupRequest(BaseModel):
    name: str
    email: str
    password: str


class SigninRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    token: str
    token_type: str = "bearer"
    id: str
    name: str
    email: str
    role: str
    profile_image_url: str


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

@router.post("/signup", response_model=AuthResponse)
async def signup(form: SignupRequest, db: Session = Depends(get_db)):
    """Register a new user account."""
    if not ENABLE_SIGNUP:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Signup is disabled",
        )

    # Check if email already exists
    existing = db.query(Auth).filter(Auth.email == form.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Determine role (first user = admin)
    user_count = db.query(User).count()
    role = "admin" if user_count == 0 else DEFAULT_USER_ROLE

    # Create user
    user_id = str(uuid.uuid4())
    now = time.time()

    user = User(
        id=user_id,
        name=form.name,
        email=form.email,
        role=role,
        profile_image_url="/user.png",
        created_at=now,
        updated_at=now,
        last_active_at=now,
    )
    db.add(user)

    # Create auth record
    auth = Auth(
        id=user_id,
        email=form.email,
        password=get_password_hash(form.password),
        active="true",
        created_at=now,
        updated_at=now,
    )
    db.add(auth)
    db.commit()

    # Generate token
    token = create_token({"sub": user_id})

    return AuthResponse(
        token=token,
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
        profile_image_url=user.profile_image_url,
    )


@router.post("/signin", response_model=AuthResponse)
async def signin(form: SigninRequest, db: Session = Depends(get_db)):
    """Sign in with email and password."""
    auth = db.query(Auth).filter(Auth.email == form.email).first()
    if not auth:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    if not verify_password(form.password, auth.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    user = db.query(User).filter(User.id == auth.id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    # Update last active
    user.last_active_at = time.time()
    db.commit()

    # Generate token
    token = create_token({"sub": user.id})

    return AuthResponse(
        token=token,
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
        profile_image_url=user.profile_image_url,
    )


@router.get("/", response_model=UserResponse)
async def get_session_user(user: User = Depends(get_current_user)):
    """Get current authenticated user."""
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
