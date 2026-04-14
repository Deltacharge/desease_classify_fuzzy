"""
Authentication Routes
=====================
User registration and login endpoints.
"""

from fastapi import APIRouter, HTTPException, status
from .models import UserRegister, UserLogin, Token, UserResponse
from .utils import hash_password, verify_password, create_access_token
from ..database import get_connection, dict_from_row

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserRegister):
    """Register a new user account."""
    conn = get_connection()
    try:
        # Check if username exists
        existing = conn.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?",
            (user.username, user.email)
        ).fetchone()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username or email already registered"
            )

        # Create user
        hashed = hash_password(user.password)
        cursor = conn.execute(
            "INSERT INTO users (username, email, hashed_password, full_name) VALUES (?, ?, ?, ?)",
            (user.username, user.email, hashed, user.full_name)
        )
        conn.commit()

        return UserResponse(
            id=cursor.lastrowid,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
        )
    finally:
        conn.close()


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    """Authenticate user and return JWT token."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, username, email, full_name, hashed_password FROM users WHERE username = ?",
            (credentials.username,)
        ).fetchone()

        if row is None or not verify_password(credentials.password, row['hashed_password']):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )

        token = create_access_token({
            "user_id": row['id'],
            "username": row['username'],
        })

        return Token(
            access_token=token,
            username=row['username'],
            user_id=row['id'],
        )
    finally:
        conn.close()
