import json
import os
from datetime import datetime, timezone
from typing import Optional

import aiofiles
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from config import UPLOAD_DIR, settings
from database import get_db
from models import Submission, User, Evaluation, TeacherScore
from auth import get_current_user, require_teacher

router = APIRouter(prefix="/api", tags=["submissions"])


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    project_id: Optional[int] = Form(None),
    student_name: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    file_ext = os.path.splitext(file.filename or "file")[1].lower()
    safe_name = f"{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}_{id(file)}{file_ext}"
    file_path = UPLOAD_DIR / safe_name

    content = await file.read()
    if len(content) > settings.max_file_size_mb * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"文件大小不能超过{settings.max_file_size_mb}MB")

    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)

    submission = Submission(
        file_name=file.filename or safe_name,
        file_path=str(file_path),
        student_id=current_user.id,
        student_name=student_name or current_user.username,
        project_id=project_id,
    )
    db.add(submission)
    await db.commit()
    await db.refresh(submission)

    return {
        "success": True,
        "id": submission.id,
        "fileName": submission.file_name,
        "message": "上传成功",
    }


@router.post("/submit-git")
async def submit_git(
    project_id: int = Form(...),
    git_url: str = Form(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    import re
    if not re.match(r"^https?://", git_url):
        raise HTTPException(status_code=400, detail="Git 地址格式不正确")

    repo_name = git_url.rstrip("/").split("/")[-1].replace(".git", "") or "git-repo"
    submission = Submission(
        file_name=repo_name,
        file_path=f"git://{git_url}",
        student_id=current_user.id,
        student_name=current_user.username,
        project_id=project_id,
        git_url=git_url,
        source_type="git",
    )
    db.add(submission)
    await db.commit()
    await db.refresh(submission)
    return {
        "success": True,
        "id": submission.id,
        "fileName": repo_name,
        "sourceType": "git",
        "message": "Git 地址提交成功",
    }


@router.get("/submissions")
async def get_submissions(
    page: int = 1,
    page_size: int = 20,
    q: str = "",
    project_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Submission).order_by(Submission.upload_time.desc())

    if current_user.role == "student":
        query = query.where(Submission.student_id == current_user.id)

    if q:
        query = query.where(Submission.file_name.ilike(f"%{q}%"))
    if project_id:
        query = query.where(Submission.project_id == project_id)

    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    submissions = result.scalars().all()

    sub_ids = [s.id for s in submissions]
    eval_result = await db.execute(select(Evaluation.submission_id, Evaluation.total_score).where(Evaluation.submission_id.in_(sub_ids))) if sub_ids else None
    eval_map = {row.submission_id: row.total_score for row in eval_result.fetchall()} if eval_result else {}

    return {
        "items": [
            {
                "id": s.id,
                "fileName": s.file_name,
                "projectId": s.project_id,
                "studentName": s.student_name,
                "uploadTime": s.upload_time.strftime("%Y-%m-%d %H:%M") if s.upload_time else "",
                "sourceType": s.source_type,
                "gitUrl": s.git_url or "",
                "evaluated": s.id in eval_map,
                "totalScore": eval_map.get(s.id),
            }
            for s in submissions
        ],
        "total": total,
        "page": page,
        "pageSize": page_size,
    }


@router.get("/submissions/{submission_id}")
async def get_submission(
    submission_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Submission).where(Submission.id == submission_id))
    submission = result.scalar_one_or_none()
    if not submission:
        raise HTTPException(status_code=404, detail="提交记录不存在")

    if current_user.role == "student" and submission.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权查看其他学生的提交")

    return {
        "id": submission.id,
        "fileName": submission.file_name,
        "projectId": submission.project_id,
        "studentName": submission.student_name,
        "uploadTime": submission.upload_time.strftime("%Y-%m-%d %H:%M") if submission.upload_time else "",
    }


@router.get("/submissions/project/{project_id}")
async def get_submissions_by_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Submission).where(Submission.project_id == project_id).order_by(Submission.upload_time.desc())
    )
    submissions = result.scalars().all()
    return [
        {
            "id": s.id,
            "fileName": s.file_name,
            "projectId": s.project_id,
            "studentName": s.student_name,
            "uploadTime": s.upload_time.strftime("%Y-%m-%d %H:%M") if s.upload_time else "",
        }
        for s in submissions
    ]
