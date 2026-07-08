from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt as bcrypt_lib
from jose import JWTError, jwt
from fastapi import Header, HTTPException, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database import get_db
from models import User


def hash_password(password: str) -> str:
    return bcrypt_lib.hashpw(password.encode(), bcrypt_lib.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt_lib.checkpw(password.encode(), hashed.encode())


def create_access_token(username: str, role: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": username,
        "role": role,
        "exp": expire,
    }
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def decode_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
        return {"username": payload.get("sub"), "role": payload.get("role")}
    except JWTError:
        return None


async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="未登录或token已过期")
    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="未登录或token已过期")
    result = await db.execute(select(User).where(User.username == payload["username"]))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user


async def require_admin(user: User = Depends(get_current_user)) -> User:
    role_str = user.role.value if hasattr(user.role, 'value') else str(user.role)
    if role_str != "admin":
        raise HTTPException(status_code=403, detail="无权限")
    return user


async def require_teacher(user: User = Depends(get_current_user)) -> User:
    role_str = user.role.value if hasattr(user.role, 'value') else str(user.role)
    if role_str not in ("admin", "teacher"):
        raise HTTPException(status_code=403, detail="无权限")
    return user
