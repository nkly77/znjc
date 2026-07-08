from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Project, User
from schemas import ProjectRequest, ProjectResponse
from auth import get_current_user, require_teacher

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("")
async def get_projects(
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Project).order_by(Project.id))
    projects = result.scalars().all()
    return [
        {"id": p.id, "name": p.name, "description": p.description}
        for p in projects
    ]


@router.post("")
async def create_project(
    request: ProjectRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    project = Project(name=request.name, description=request.description)
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return {"code": 200, "message": "创建成功", "data": {"id": project.id, "name": project.name}}


@router.put("/{project_id}")
async def update_project(
    project_id: int,
    request: ProjectRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    project.name = request.name
    project.description = request.description
    await db.commit()
    return {"code": 200, "message": "更新成功"}


@router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    await db.delete(project)
    await db.commit()
    return {"code": 200, "message": "删除成功"}
