from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import User
from schemas import UserResponse, UpdateUserRequest, ChangePasswordRequest
from auth import hash_password, verify_password, get_current_user, require_admin
from audit import log_action

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("")
async def get_users(
    page: int = 1,
    page_size: int = 20,
    q: str = "",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    query = select(User).order_by(User.created_at.desc())
    if q:
        query = query.where(
            User.username.ilike(f"%{q}%")
            | User.email.ilike(f"%{q}%")
            | User.student_id.ilike(f"%{q}%")
        )

    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    users = result.scalars().all()

    return {
        "code": 200,
        "data": [
            {
                "id": u.id,
                "username": u.username,
                "role": u.role.value,
                "email": u.email,
                "studentId": u.student_id,
                "createdAt": u.created_at.isoformat() if u.created_at else "",
            }
            for u in users
        ],
        "total": total,
        "page": page,
        "pageSize": page_size,
    }


@router.post("")
async def create_user(
    request: dict,
    req: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    username = request.get("username")
    password = request.get("password", "123456")
    role = request.get("role", "student")
    email = request.get("email", "")
    student_id = request.get("studentId", "")

    result = await db.execute(select(User).where(User.username == username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="用户名已存在")

    user = User(
        username=username,
        password_hash=hash_password(password),
        role=role,
        email=email,
        student_id=student_id,
    )
    db.add(user)
    await db.commit()
    await log_action(db, current_user.username, "新增用户", "用户", f"用户名: {username}, 角色: {role}", req)
    return {"code": 200, "message": "添加成功"}


@router.put("/{username}")
async def update_user(
    username: str,
    request: UpdateUserRequest,
    req: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role.value != "admin" and current_user.username != username:
        raise HTTPException(status_code=403, detail="无权限")

    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    if request.password:
        user.password_hash = hash_password(request.password)
    if request.role and current_user.role.value == "admin":
        user.role = request.role
    if request.email is not None:
        user.email = request.email
    if request.studentId is not None:
        user.student_id = request.studentId
    if request.phone is not None:
        user.phone = request.phone
    if request.gender is not None:
        user.gender = request.gender
    if request.bio is not None:
        user.bio = request.bio

    await db.commit()
    await log_action(db, current_user.username, "编辑用户", "用户", f"用户名: {username}", req)
    return {"code": 200, "message": "编辑成功"}


@router.post("/change-password")
async def change_password(
    request: ChangePasswordRequest,
    req: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(request.old_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="当前密码不正确")
    if request.new_password == request.old_password:
        raise HTTPException(status_code=400, detail="新密码不可和原密码相同")

    current_user.password_hash = hash_password(request.new_password)
    await db.commit()
    await log_action(db, current_user.username, "修改密码", "用户", f"用户名: {current_user.username}", req)
    return {"code": 200, "message": "密码修改成功"}


@router.delete("/{username}")
async def delete_user(
    username: str,
    req: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    if username == current_user.username:
        raise HTTPException(status_code=400, detail="不能删除当前登录账号")

    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    await db.delete(user)
    await db.commit()
    await log_action(db, current_user.username, "删除用户", "用户", f"用户名: {username}", req)
    return {"code": 200, "message": "删除成功"}


@router.get("/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
):
    return {
        "code": 200,
        "data": {
            "id": current_user.id,
            "username": current_user.username,
            "role": current_user.role.value,
            "email": current_user.email,
            "studentId": current_user.student_id,
            "phone": current_user.phone,
            "gender": current_user.gender,
            "bio": current_user.bio,
        },
    }
