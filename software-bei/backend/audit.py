from datetime import datetime, timezone
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from models import AuditLog


async def log_action(
    db: AsyncSession,
    username: str,
    action: str,
    resource: str = "",
    detail: str = "",
    request: Request = None,
):
    ip = request.client.host if request and request.client else ""
    log = AuditLog(
        username=username,
        action=action,
        resource=resource,
        detail=detail,
        ip=ip,
    )
    db.add(log)
    await db.commit()
