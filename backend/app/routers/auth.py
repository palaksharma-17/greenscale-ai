
import hashlib
import secrets

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.database import get_db
from backend.app.models import User


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# ============================================================
# PASSWORD SECURITY
# ============================================================

ITERATIONS = 120000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        ITERATIONS
    ).hex()

    return f"pbkdf2_sha256${ITERATIONS}${salt}${password_hash}"


def verify_password(
    entered_password: str,
    stored_hash: str
) -> bool:

    try:
        algorithm, iterations, salt, original_hash = (
            stored_hash.split("$")
        )

        if algorithm != "pbkdf2_sha256":
            return False

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            entered_password.encode("utf-8"),
            salt.encode("utf-8"),
            int(iterations)
        ).hex()

        return secrets.compare_digest(
            calculated_hash,
            original_hash
        )

    except (ValueError, TypeError):
        return False


# ============================================================
# REQUEST SCHEMAS
# ============================================================

class SignupRequest(BaseModel):
    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=6,
        max_length=128
    )


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ============================================================
# RESPONSE SCHEMAS
# ============================================================

class UserResponse(BaseModel):
    serial_no: int
    full_name: str
    email: EmailStr
    created_at: str


class AuthResponse(BaseModel):
    message: str
    user: UserResponse


# ============================================================
# SIGNUP API - POSTGRESQL
# ============================================================

@router.post(
    "/signup",
    response_model=AuthResponse
)
def signup(
    request: SignupRequest,
    db: Session = Depends(get_db)
):

    full_name = request.full_name.strip()
    email = str(request.email).strip().lower()

    if len(full_name) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid full name."
        )

    password_hash = hash_password(request.password)

    user = User(
        full_name=full_name,
        email=email,
        password_hash=password_hash
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists."
        )

    return {
        "message": "Account created successfully.",
        "user": {
            "serial_no": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "created_at": user.created_at.isoformat()
        }
    }


# ============================================================
# LOGIN API - POSTGRESQL
# ============================================================

@router.post(
    "/login",
    response_model=AuthResponse
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):

    email = str(request.email).strip().lower()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    if not verify_password(
        request.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    return {
        "message": "Login successful.",
        "user": {
            "serial_no": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "created_at": user.created_at.isoformat()
        }
    }
