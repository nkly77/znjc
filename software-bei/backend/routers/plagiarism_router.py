import json
import os

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import get_current_user, require_teacher
from database import get_db
from models import Submission, User
from services.plagiarism import check_submission, get_all_submission_paths, similarity as calc_similarity, _read_file_content

router = APIRouter(prefix="/api", tags=["plagiarism"])


@router.get("/plagiarism/check/{submission_id}")
async def plagiarism_check(
    submission_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    result = await db.execute(select(Submission).where(Submission.id == submission_id))
    submission = result.scalar_one_or_none()
    if not submission:
        raise HTTPException(status_code=404, detail="提交记录不存在")

    if not os.path.exists(submission.file_path):
        raise HTTPException(status_code=400, detail="提交文件不存在")

    all_subs = await db.execute(select(Submission))
    all_paths = [s.file_path for s in all_subs.scalars().all() if os.path.exists(s.file_path)]
    if len(all_paths) < 2:
        return {"items": [], "total": 0, "similarity": 0}

    results = check_submission(submission.file_path, all_paths)
    avg_sim = round(sum(r["similarity"] for r in results) / max(len(results), 1), 1) if results else 0
    return {"items": results, "total": len(results), "similarity": avg_sim}


@router.get("/plagiarism/check-all")
async def plagiarism_check_all(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    all_subs = await db.execute(select(Submission))
    paths = [s.file_path for s in all_subs.scalars().all() if os.path.exists(s.file_path)]

    if len(paths) < 2:
        return {"pairs": []}

    pairs = []
    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            c1 = _read_file_content(paths[i])
            c2 = _read_file_content(paths[j])
            if c1 and c2:
                sim = calc_similarity(c1, c2)
                if sim >= 50:
                    pairs.append({
                        "file1": os.path.basename(paths[i]),
                        "file2": os.path.basename(paths[j]),
                        "similarity": sim,
                    })
    pairs.sort(key=lambda x: x["similarity"], reverse=True)
    return {"pairs": pairs[:20], "total": len(pairs)}
