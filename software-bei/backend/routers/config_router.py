from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import SystemConfig, User
from schemas import SystemConfigResponse, SystemConfigUpdateRequest
from auth import require_admin
from audit import log_action

router = APIRouter(prefix="/api/config", tags=["config"])


@router.get("")
async def get_config(
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(SystemConfig).where(SystemConfig.id == 1))
    config = result.scalar_one_or_none()
    if not config:
        config = SystemConfig()
        db.add(config)
        await db.commit()
    return {
        "systemName": config.system_name,
        "version": config.version,
        "allowRegister": config.allow_register,
        "allowUpload": config.allow_upload,
        "maxFileSize": config.max_file_size,
        "announcement": config.announcement,
    }


@router.put("")
async def update_config(
    request: SystemConfigUpdateRequest,
    req: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    result = await db.execute(select(SystemConfig).where(SystemConfig.id == 1))
    config = result.scalar_one_or_none()
    if not config:
        config = SystemConfig()
        db.add(config)

    if request.systemName is not None:
        config.system_name = request.systemName
    if request.allowRegister is not None:
        config.allow_register = request.allowRegister
    if request.allowUpload is not None:
        config.allow_upload = request.allowUpload
    if request.maxFileSize is not None:
        config.max_file_size = request.maxFileSize
    if request.announcement is not None:
        config.announcement = request.announcement

    await db.commit()

    changed = []
    if request.systemName is not None:
        changed.append("系统名称")
    if request.allowRegister is not None:
        changed.append("允许注册")
    if request.allowUpload is not None:
        changed.append("允许上传")
    if request.maxFileSize is not None:
        changed.append("最大文件大小")
    if request.announcement is not None:
        changed.append("系统公告")
    detail = "、".join(changed) + " 已更新"
    if request.announcement:
        detail += f" | 公告内容: {request.announcement[:100]}"
    await log_action(db, current_user.username, "系统配置", "系统管理", detail, req)

    return {"code": 200, "message": "配置已更新"}
