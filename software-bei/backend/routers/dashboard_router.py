from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone, timedelta

from database import get_db
from models import Project, Submission, Evaluation, User, AuditLog
from auth import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project_count_result = await db.execute(select(func.count(Project.id)))
    project_count = project_count_result.scalar() or 0

    submission_count_result = await db.execute(select(func.count(Submission.id)))
    submission_count = submission_count_result.scalar() or 0

    eval_count_result = await db.execute(select(func.count(Evaluation.id)))
    eval_count = eval_count_result.scalar() or 0

    avg_result = await db.execute(select(func.avg(Evaluation.total_score)))
    avg_score = avg_result.scalar()
    avg_score = round(avg_score, 1) if avg_score else 0

    avg_code = await db.execute(select(func.avg(Evaluation.code_quality)))
    avg_doc = await db.execute(select(func.avg(Evaluation.doc_standard)))
    avg_func = await db.execute(select(func.avg(Evaluation.func_achieve)))

    return {
        "projectCount": project_count,
        "submissionCount": submission_count,
        "evaluatedCount": eval_count,
        "avgScore": avg_score,
        "avgCodeQuality": round(avg_code.scalar() or 0, 1),
        "avgDocStandard": round(avg_doc.scalar() or 0, 1),
        "avgFuncAchieve": round(avg_func.scalar() or 0, 1),
    }


@router.get("/workbench")
async def get_workbench(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Recent evaluations (last 10)
    recent_result = await db.execute(
        select(Evaluation, Submission)
        .join(Submission, Evaluation.submission_id == Submission.id)
        .order_by(Evaluation.created_at.desc())
        .limit(10)
    )
    recent_rows = recent_result.all()

    # Pending evaluations: submissions without evaluation, exclude current user's own if student
    sub_ids_with_eval = await db.execute(select(Evaluation.submission_id))
    evaluated_ids = {row[0] for row in sub_ids_with_eval.fetchall()}

    pending_query = select(Submission).order_by(Submission.upload_time.desc())
    if evaluated_ids:
        pending_query = pending_query.where(~Submission.id.in_(evaluated_ids))
    pending_result = await db.execute(pending_query)
    pending_submissions = pending_result.scalars().all()

    # Recent audit logs as system notifications (last 10)
    log_result = await db.execute(
        select(AuditLog).order_by(AuditLog.id.desc()).limit(10)
    )
    logs = log_result.scalars().all()

    # Stats counts
    project_count = (await db.execute(select(func.count(Project.id)))).scalar() or 0
    submission_count = (await db.execute(select(func.count(Submission.id)))).scalar() or 0
    eval_count = (await db.execute(select(func.count(Evaluation.id)))).scalar() or 0
    avg_result = await db.execute(select(func.avg(Evaluation.total_score)))
    avg_score = round(avg_result.scalar() or 0, 1)

    return {
        "stats": {
            "projectCount": project_count,
            "submissionCount": submission_count,
            "evaluatedCount": eval_count,
            "pendingCount": len(pending_submissions),
            "avgScore": avg_score,
        },
        "recentEvaluations": [
            {
                "submissionId": ev.id,
                "studentName": sub.student_name,
                "fileName": sub.file_name,
                "totalScore": ev.total_score,
                "submitTime": (ev.created_at + timedelta(hours=8)).strftime("%Y-%m-%d %H:%M") if ev.created_at else "",
                "evaluateTime": "",
            }
            for ev, sub in recent_rows
        ],
        "pendingEvaluations": [
            {
                "id": sub.id,
                "studentName": sub.student_name,
                "fileName": sub.file_name,
                "projectId": sub.project_id,
                "submitTime": sub.upload_time.strftime("%Y-%m-%d %H:%M") if sub.upload_time else "",
            }
            for sub in pending_submissions
        ],
        "notifications": [
            {
                "id": log.id,
                "action": log.action,
                "detail": log.detail or "",
                "username": log.username or "",
                "time": (log.created_at + timedelta(hours=8)).strftime("%Y-%m-%d %H:%M") if log.created_at else "",
            }
            for log in logs
        ],
    }
