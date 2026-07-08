from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import User, UserRole
from schemas import RegisterRequest, LoginRequest, UserResponse, UpdateUserRequest
from auth import hash_password, verify_password, create_access_token, get_current_user, require_admin
from audit import log_action

router = APIRouter(prefix="/api", tags=["auth"])


@router.get("/health")
async def health_check():
    return {"code": 200, "message": "服务正常"}


@router.post("/register")
async def register(request: RegisterRequest, req: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == request.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="用户名已存在")

    user = User(
        username=request.username,
        password_hash=hash_password(request.password),
        role=UserRole(request.role),
        email=request.email or "",
        student_id=request.studentId or "",
    )
    db.add(user)
    await db.commit()
    await log_action(db, request.username, "注册", "用户", f"角色: {request.role}", req)
    return {"code": 200, "message": "注册成功"}


@router.post("/login")
async def login(request: LoginRequest, req: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == request.username))
    user = result.scalar_one_or_none()
    if not user:
        return {"code": 404, "message": "用户不存在，请先注册"}
    if not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=400, detail="密码错误")
    if user.role.value != request.role:
        raise HTTPException(status_code=400, detail=f"身份不匹配，该账号不是{ {'admin':'管理员','teacher':'教师','student':'学生'}.get(request.role,request.role) }")

    token = create_access_token(user.username, user.role.value)
    await log_action(db, user.username, "登录", "用户", f"角色: {user.role.value}", req)
    return {
        "code": 200,
        "message": "登录成功",
        "token": token,
        "role": user.role.value,
        "username": user.username,
    }


@router.post("/register/admin")
async def register_admin(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username == "admin"))
    if result.scalar_one_or_none():
        return {"code": 200, "message": "管理员已存在"}
    user = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.admin,
        email="admin@example.com",
        student_id="ADMIN001",
    )
    db.add(user)
    await db.commit()
    return {"code": 200, "message": "默认管理员已创建"}
