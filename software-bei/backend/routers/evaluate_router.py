import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models import Submission, Evaluation, TeacherScore, Project, User
from schemas import EvaluateRequest, EvaluateResponse, TeacherScoreRequest
from auth import get_current_user, require_teacher
from services.plagiarism import _read_file_content as read_file
from services.ai_service import analyze_with_ai

router = APIRouter(prefix="/api", tags=["evaluate"])


def _read_file_content(file_path: str) -> str:
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except FileNotFoundError:
        return ""
    except Exception:
        return ""


def _analyze_code(file_path: str) -> dict:
    ext = file_path.rsplit(".", 1)[-1].lower() if "." in file_path else ""
    content = _read_file_content(file_path)
    lines = content.split("\n")
    total_lines = len(lines)
    non_blank = [l for l in lines if l.strip()]
    code_lines = len(non_blank)

    # Comment counting
    comment_lines = 0
    if ext == "py":
        comment_lines = sum(1 for l in lines if l.strip().startswith("#"))
        in_multiline = False
        for l in lines:
            s = l.strip()
            if s.startswith('"""') or s.startswith("'''"):
                in_multiline = not in_multiline
                comment_lines += 1
            elif in_multiline:
                comment_lines += 1
    elif ext in ("js", "ts", "jsx", "tsx", "java", "cpp", "c", "go", "rs"):
        in_block = False
        for l in lines:
            s = l.strip()
            if s.startswith("/*"):
                in_block = True
            if in_block:
                comment_lines += 1
            if s.endswith("*/"):
                in_block = False
            if s.startswith("//"):
                comment_lines += 1

    comment_ratio = comment_lines / max(code_lines, 1)

    # Code quality scoring
    has_functions = bool(re.search(r"(def |function |=>|async )", content))
    has_classes = bool(re.search(r"(class |interface )", content))
    has_docstrings = bool(re.search(r'(""".*?""|\'\'\'.*?\'\'|/\*\*.*?\*/|/// )', content, re.DOTALL))
    has_try_catch = bool(re.search(r"(try:|except |catch\s*\()", content))
    has_type_hints = bool(re.search(r":[a-zA-Z]+\s*=|->\s*[a-zA-Z]", content))
    has_imports = bool(re.search(r"(import |from |require|using )", content))
    has_loops = bool(re.search(r"(for |while )", content))
    has_async = bool(re.search(r"(async |await )", content))

    code_quality = 60
    if has_functions:
        code_quality += 5
    if has_classes:
        code_quality += 5
    if has_docstrings:
        code_quality += 5
    if has_try_catch:
        code_quality += 5
    if has_type_hints:
        code_quality += 3
    if code_lines > 10:
        code_quality += 5
    if comment_ratio > 0.1:
        code_quality += 7
    if comment_ratio > 0.2:
        code_quality += 3
    if has_loops:
        code_quality += 2
    code_quality = min(100, code_quality)

    # Documentation scoring
    doc_standard = 60
    if has_docstrings:
        doc_standard += 10
    if comment_ratio > 0.05:
        doc_standard += 5
    if comment_ratio > 0.15:
        doc_standard += 5
    if code_lines > 20:
        doc_standard += 5
    if has_functions:
        doc_standard += 5
    if ext in ("md", "txt", "doc", "docx"):
        doc_standard = 80
    doc_standard = min(100, doc_standard)

    # Functionality scoring
    func_achieve = 60
    if has_functions:
        func_achieve += 10
    if has_classes:
        func_achieve += 5
    if code_lines > 20:
        func_achieve += 5
    if code_lines > 50:
        func_achieve += 5
    if has_try_catch:
        func_achieve += 5
    if has_imports:
        func_achieve += 3
    if has_async:
        func_achieve += 2
    if ext in ("html", "css"):
        func_achieve = 75
    func_achieve = min(100, func_achieve)

    # AI score - advanced heuristics mimicking ML model
    ai_score = 50.0
    ai_factors = []

    # Code complexity factor
    complexity = 0
    func_count = len(re.findall(r"(def |function |=>)", content))
    class_count = len(re.findall(r"(class |interface )", content))
    loop_count = len(re.findall(r"(for |while )", content))
    branch_count = len(re.findall(r"(if |elif |else:)", content))

    complexity = func_count * 3 + class_count * 5 + loop_count * 2 + branch_count
    if complexity > 20:
        ai_factors.append(("代码复杂度高", 10))
    elif complexity > 10:
        ai_factors.append(("代码复杂度中等", 5))
    else:
        ai_factors.append(("代码复杂度较低", 0))

    # Code style factor
    has_consistent_indent = all(
        l.startswith(("    ", "\t")) for l in non_blank if l.startswith(("    ", "\t", "def ", "class ", "if ", "for ", "while "))
    ) if non_blank else False
    if has_consistent_indent:
        ai_factors.append(("缩进风格一致", 5))

    # Naming convention
    has_good_names = bool(re.search(r"[a-z]+_[a-z]+", content)) or bool(re.search(r"[a-z][a-z0-9]*\(.*\)", content))
    if has_good_names:
        ai_factors.append(("命名规范", 5))

    # Modularity
    if func_count >= 3:
        ai_factors.append(("代码模块化程度高", 8))
    elif func_count >= 1:
        ai_factors.append(("代码有基本模块化", 3))

    # Completeness
    if code_lines > 100:
        ai_factors.append(("代码量充足", 7))
    elif code_lines > 50:
        ai_factors.append(("代码量适中", 4))

    for _, score in ai_factors:
        ai_score += score
    ai_score = min(100, max(0, ai_score))

    return {
        "code_quality": code_quality,
        "doc_standard": doc_standard,
        "func_achieve": func_achieve,
        "total_lines": total_lines,
        "code_lines": code_lines,
        "comment_lines": comment_lines,
        "has_functions": has_functions,
        "has_classes": has_classes,
        "has_docstrings": has_docstrings,
        "has_try_catch": has_try_catch,
        "ai_score": round(ai_score, 1),
        "ai_factors": ai_factors,
        "complexity": complexity,
        "func_count": func_count,
        "class_count": class_count,
    }


def _generate_feedback(scores: dict) -> str:
    parts = []
    s = scores

    if s["code_lines"] == 0:
        return "文件为空或无法读取内容，请上传有效的代码文件。"

    if s["code_lines"] < 10:
        parts.append("代码量较少，建议补充更多功能实现")
    elif s["code_lines"] < 50:
        parts.append("代码量适中，结构基本合理")
    else:
        parts.append("代码量充足，结构清晰")

    if not s["has_functions"]:
        parts.append("缺少函数定义，建议将代码模块化")
    else:
        parts.append("代码已进行函数封装，模块化良好")

    if s["has_classes"]:
        parts.append("使用了面向对象设计")
    if s["has_docstrings"]:
        parts.append("代码包含文档注释，可读性好")
    if not s["has_docstrings"]:
        parts.append("建议添加注释和文档字符串提高代码可读性")
    if s["has_try_catch"]:
        parts.append("异常处理完善")
    else:
        parts.append("缺少异常处理，建议增加 try-catch 机制")

    comment_pct = round(s["comment_lines"] / max(s["code_lines"], 1) * 100)
    if comment_pct < 5:
        parts.append("注释比例偏低，建议补充必要注释")
    elif comment_pct < 15:
        parts.append("注释比例适中")
    else:
        parts.append("注释充分，代码可维护性好")

    return "。".join(parts) + "。"


def _detect_vulnerabilities(file_path: str) -> list:
    content = _read_file_content(file_path)
    vulns = []
    ext = file_path.rsplit(".", 1)[-1].lower() if "." in file_path else ""

    if not content:
        return vulns

    lines = content.split("\n")
    code_keywords = {"py", "js", "ts", "jsx", "tsx", "java", "cpp", "c", "go", "rs", "php", "rb", "kt", "swift"}
    if ext not in code_keywords:
        return vulns

    for i, line in enumerate(lines, 1):
        stripped = line.strip()

        if re.search(r"password\s*=\s*['\"][^'\"]+['\"]", stripped, re.IGNORECASE):
            vulns.append({
                "location": f"{os.path.basename(file_path)}:{i}",
                "type": "严重",
                "description": "代码中硬编码了密码",
                "suggestion": "将密码移入环境变量或配置文件",
            })

        if ext == "py" and stripped == "except:":
            vulns.append({
                "location": f"{os.path.basename(file_path)}:{i}",
                "type": "警告",
                "description": "使用了裸 except，会捕获所有异常包括键盘中断",
                "suggestion": "改为 except Exception: 或指定具体异常类型",
            })

        if ext in ("py", "js", "ts") and re.search(r"(\bexec\b|\beval\b)\s*\(", stripped):
            vulns.append({
                "location": f"{os.path.basename(file_path)}:{i}",
                "type": "严重",
                "description": "使用了 exec/eval 动态执行代码，存在注入风险",
                "suggestion": "避免使用 eval/exec，改用安全替代方案",
            })

        if re.search(r"(SELECT|INSERT|UPDATE|DELETE)\s+.*\+\s*['\"]", stripped, re.IGNORECASE):
            vulns.append({
                "location": f"{os.path.basename(file_path)}:{i}",
                "type": "严重",
                "description": "SQL 语句存在字符串拼接，可能导致 SQL 注入",
                "suggestion": "使用参数化查询或 ORM 框架",
            })

        if re.search(r"(api_key|secret|token)\s*=\s*['\"][^'\"]+['\"]", stripped, re.IGNORECASE):
            vulns.append({
                "location": f"{os.path.basename(file_path)}:{i}",
                "type": "严重",
                "description": "代码中硬编码了 API 密钥或令牌",
                "suggestion": "使用环境变量存储敏感信息",
            })

    # Limit to avoid overwhelming output
    return vulns[:10]


@router.post("/evaluate", response_model=EvaluateResponse)
async def evaluate(
    request: EvaluateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    result = await db.execute(select(Submission).where(Submission.id == request.submission_id))
    submission = result.scalar_one_or_none()
    if not submission:
        raise HTTPException(status_code=404, detail="提交记录不存在")

    scores = _analyze_code(submission.file_path)
    weights = request.criteria.get("weights", {"code_quality": 0.4, "doc_standard": 0.3, "func_achieve": 0.3})

    content = _read_file_content(submission.file_path)

    project_name = ""
    project_description = ""
    if submission.project_id:
        p_result = await db.execute(select(Project).where(Project.id == submission.project_id))
        project = p_result.scalar_one_or_none()
        if project:
            project_name = project.name or ""
            project_description = project.description or ""

    ai_result = await analyze_with_ai(
        file_content=content or "",
        file_name=submission.file_name,
        project_name=project_name,
        project_description=project_description,
    ) if content else None

    ai_enabled = ai_result is not None
    if ai_result:
        scores["code_quality"] = ai_result["code_quality"]
        scores["doc_standard"] = ai_result["doc_standard"]
        scores["func_achieve"] = ai_result["func_achieve"]
        scores["logic_design"] = ai_result.get("logic_design", ai_result["code_quality"])
        scores["innovation"] = ai_result.get("innovation", ai_result["func_achieve"])
        scores["ai_score"] = ai_result["total_score"]
        scores["ai_factors"] = ai_result.get("ai_factors", [])
        feedback = ai_result["feedback"]
        vulnerabilities = ai_result.get("vulnerabilities", [])
        ai_score_val = ai_result["total_score"]
    else:
        feedback = _generate_feedback(scores)
        vulnerabilities = _detect_vulnerabilities(submission.file_path)
        ai_score_val = scores["ai_score"]
        scores["logic_design"] = (scores["code_quality"] + scores["func_achieve"]) // 2
        scores["innovation"] = scores["func_achieve"]

    total = (
        scores["code_quality"] * weights.get("code_quality", 0.25)
        + scores["doc_standard"] * weights.get("doc_standard", 0.2)
        + scores["func_achieve"] * weights.get("func_achieve", 0.2)
        + scores["logic_design"] * weights.get("logic_design", 0.2)
        + scores["innovation"] * weights.get("innovation", 0.15)
    )

    existing = await db.execute(select(Evaluation).where(Evaluation.submission_id == request.submission_id))
    ev = existing.scalar_one_or_none()
    if ev:
        ev.code_quality = scores["code_quality"]
        ev.doc_standard = scores["doc_standard"]
        ev.func_achieve = scores["func_achieve"]
        ev.total_score = round(total, 1)
        ev.feedback = feedback
        ev.vulnerabilities = json.dumps(vulnerabilities, ensure_ascii=False)
        ev.created_at = datetime.now(timezone.utc)
    else:
        ev = Evaluation(
            submission_id=request.submission_id,
            code_quality=scores["code_quality"],
            doc_standard=scores["doc_standard"],
            func_achieve=scores["func_achieve"],
            total_score=round(total, 1),
            feedback=feedback,
            vulnerabilities=json.dumps(vulnerabilities, ensure_ascii=False),
        )
        db.add(ev)
    await db.commit()

    return EvaluateResponse(
        code_quality=scores["code_quality"],
        doc_standard=scores["doc_standard"],
        func_achieve=scores["func_achieve"],
        logic_design=scores["logic_design"],
        innovation=scores["innovation"],
        total_score=round(total, 1),
        feedback=feedback,
        vulnerabilities=vulnerabilities,
        ai_score=ai_score_val,
        ai_factors=scores["ai_factors"],
        complexity=scores["complexity"],
        ai_enabled=ai_enabled,
    )


@router.post("/teacher-score")
async def save_teacher_score(
    request: TeacherScoreRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    existing = await db.execute(select(TeacherScore).where(TeacherScore.submission_id == request.submission_id))
    ts = existing.scalar_one_or_none()
    if ts:
        ts.innovation = request.innovation
        ts.teamwork = request.teamwork
        ts.completeness = request.completeness
        ts.manual = request.manual
        ts.comment = request.comment
    else:
        ts = TeacherScore(
            submission_id=request.submission_id,
            innovation=request.innovation,
            teamwork=request.teamwork,
            completeness=request.completeness,
            manual=request.manual,
            comment=request.comment,
        )
        db.add(ts)
    await db.commit()
    return {"success": True, "message": "评分已保存"}


@router.get("/teacher-score/{submission_id}")
async def get_teacher_score(
    submission_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(TeacherScore).where(TeacherScore.submission_id == submission_id))
    ts = result.scalar_one_or_none()
    if not ts:
        return {}
    return {
        "submission_id": ts.submission_id,
        "innovation": ts.innovation,
        "teamwork": ts.teamwork,
        "completeness": ts.completeness,
        "manual": ts.manual,
        "comment": ts.comment,
    }


@router.get("/evaluation/{submission_id}")
async def get_evaluation(
    submission_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Evaluation).where(Evaluation.submission_id == submission_id))
    ev = result.scalar_one_or_none()
    if not ev:
        raise HTTPException(status_code=404, detail="该提交尚未被评价")

    vulnerabilities = json.loads(ev.vulnerabilities) if ev.vulnerabilities else []
    submission = await db.execute(select(Submission).where(Submission.id == submission_id))
    sub = submission.scalar_one_or_none()
    scores = _analyze_code(sub.file_path) if sub else {}

    ts_result = await db.execute(select(TeacherScore).where(TeacherScore.submission_id == submission_id))
    ts = ts_result.scalar_one_or_none()

    return {
        "code_quality": ev.code_quality,
        "doc_standard": ev.doc_standard,
        "func_achieve": ev.func_achieve,
        "total_score": ev.total_score,
        "feedback": ev.feedback,
        "vulnerabilities": vulnerabilities,
        "ai_score": scores.get("ai_score", 0),
        "ai_factors": scores.get("ai_factors", []),
        "complexity": scores.get("complexity", 0),
        "teacher_score": ts.manual if ts else None,
        "teacher_innovation": ts.innovation if ts else None,
        "teacher_teamwork": ts.teamwork if ts else None,
        "teacher_completeness": ts.completeness if ts else None,
        "teacher_comment": ts.comment if ts else None,
    }
