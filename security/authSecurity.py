from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from fastapi import Request, HTTPException

from config import settings
from model.userModel import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_minutes: int | None = None) -> str:
    to_encode = data.copy()
    minutes = expires_minutes if expires_minutes is not None else settings.access_token_expire_minutes
    expire = datetime.utcnow() + timedelta(minutes=minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)

def get_current_user(request: Request) -> User:
    user = getattr(request.state, "current_user", None)
    if not user:
        raise HTTPException(status_code=302, detail="Not authorized", headers={"Location": "/signin"})
    return user

def get_current_user_optional(request: Request) -> User | None:
    return getattr(request.state, "current_user", None)

def get_current_admin(request: Request) -> User:
    user = get_current_user(request)
    if not getattr(user, "is_admin", False):
        raise HTTPException(status_code=302, detail="Not authorized", headers={"Location": "/signin"})
    return user
