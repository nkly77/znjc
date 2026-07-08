import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from config import UPLOAD_DIR
from database import get_db
from models import Submission, Evaluation, Project, User
from auth import get_current_user, require_teacher

router = APIRouter(prefix="/api/report", tags=["reports"])


@router.get("/data/{project_id}")
async def get_report_data(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    result = await db.execute(
        select(Submission).where(Submission.project_id == project_id).order_by(Submission.upload_time.desc())
    )
    submissions = result.scalars().all()

    evaluations = []
    total_code = total_doc = total_func = total_score = 0
    eval_count = 0
    all_vulns = []

    for s in submissions:
        ev_result = await db.execute(select(Evaluation).where(Evaluation.submission_id == s.id))
        ev = ev_result.scalar_one_or_none()
        if ev:
            total_code += ev.code_quality
            total_doc += ev.doc_standard
            total_func += ev.func_achieve
            total_score += ev.total_score
            eval_count += 1
            vulns = json.loads(ev.vulnerabilities) if ev.vulnerabilities else []
            for v in vulns:
                all_vulns.append({
                    "student": s.student_name or "未知",
                    "location": v.get("location", ""),
                    "type": v.get("type", ""),
                    "description": v.get("description", ""),
                    "suggestion": v.get("suggestion", ""),
                })
            evaluations.append({
                "student": s.student_name or "未知",
                "code_quality": ev.code_quality,
                "doc_standard": ev.doc_standard,
                "func_achieve": ev.func_achieve,
                "total": ev.total_score,
            })

    evaluations.sort(key=lambda r: r["total"], reverse=True)
    ranked = []
    for i, r in enumerate(evaluations):
        r["rank"] = i + 1
        ranked.append(r)

    avg_code = round(total_code / eval_count, 1) if eval_count else 0
    avg_doc = round(total_doc / eval_count, 1) if eval_count else 0
    avg_func = round(total_func / eval_count, 1) if eval_count else 0
    avg_total = round(total_score / eval_count, 1) if eval_count else 0

    good = sum(1 for r in ranked if r["total"] >= 85)
    avg_r = sum(1 for r in ranked if 70 <= r["total"] < 85)
    passed = sum(1 for r in ranked if 60 <= r["total"] < 70)
    failed = sum(1 for r in ranked if r["total"] < 60)

    return {
        "summary": {
            "projectCount": project_id,
            "submissionCount": len(submissions),
            "evaluatedCount": eval_count,
            "avgScore": avg_total,
            "avgCodeQuality": avg_code,
            "avgDocStandard": avg_doc,
            "avgFuncAchieve": avg_func,
        },
        "evaluations": ranked,
        "vulnerabilities": all_vulns,
        "distribution": {
            "good": good,
            "average": avg_r,
            "passed": passed,
            "failed": failed,
        },
    }


@router.get("/excel/{project_id}")
async def export_excel(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    import openpyxl

    wb = openpyxl.Workbook()

    ws1 = wb.active
    ws1.title = "评价数据明细"
    ws1.append([f"实训评价报告 - 项目{project_id}"])
    ws1.append([])
    ws1.append(["学生", "代码质量", "文档规范", "功能实现", "总分", "排名"])

    result = await db.execute(
        select(Submission).where(Submission.project_id == project_id).order_by(Submission.upload_time.desc())
    )
    submissions = result.scalars().all()

    data_rows = []
    for s in submissions:
        ev_result = await db.execute(select(Evaluation).where(Evaluation.submission_id == s.id))
        ev = ev_result.scalar_one_or_none()
        if ev:
            data_rows.append((s.student_name or "未知", ev.code_quality, ev.doc_standard, ev.func_achieve, ev.total_score))
        else:
            data_rows.append((s.student_name or "未知", 0, 0, 0, 0))

    data_rows.sort(key=lambda r: r[4], reverse=True)
    for i, row in enumerate(data_rows):
        ws1.append(list(row) + [i + 1])

    ws2 = wb.create_sheet("逻辑漏洞汇总")
    ws2.append(["学生", "漏洞位置", "类型", "漏洞描述", "修复建议"])
    for s in submissions:
        ev_result = await db.execute(select(Evaluation).where(Evaluation.submission_id == s.id))
        ev = ev_result.scalar_one_or_none()
        if ev and ev.vulnerabilities:
            vulns = json.loads(ev.vulnerabilities)
            for v in vulns:
                ws2.append([s.student_name or "未知", v.get("location", ""), v.get("type", ""), v.get("description", ""), v.get("suggestion", "")])

    output_path = UPLOAD_DIR / f"report_excel_project_{project_id}.xlsx"
    wb.save(str(output_path))
    return FileResponse(
        str(output_path),
        filename=f"实训评价报告_项目{project_id}.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@router.get("/pdf/{project_id}")
async def export_pdf(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_teacher),
):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
        FONT = 'STSong-Light'
        FONT_BOLD = 'STSong-Light'
    except ImportError:
        return {"error": "reportlab 未安装，请运行: pip install reportlab"}

    output_path = UPLOAD_DIR / f"report_pdf_project_{project_id}.pdf"
    doc = SimpleDocTemplate(str(output_path), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm)
    elements = []

    title_style = ParagraphStyle("CustomTitle", fontName=FONT_BOLD, fontSize=18, alignment=1, spaceAfter=20)
    elements.append(Paragraph(f"实训评价报告 - 项目{project_id}", title_style))

    style = ParagraphStyle("DateStyle", fontName=FONT, fontSize=10, alignment=1, spaceAfter=20, textColor=colors.grey)
    elements.append(Paragraph(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}", style))
    elements.append(Spacer(1, 20))

    result = await db.execute(
        select(Submission).where(Submission.project_id == project_id).order_by(Submission.upload_time.desc())
    )
    submissions = result.scalars().all()

    data_rows = []
    for s in submissions:
        ev_result = await db.execute(select(Evaluation).where(Evaluation.submission_id == s.id))
        ev = ev_result.scalar_one_or_none()
        if ev:
            data_rows.append((s.student_name or "未知", ev.code_quality, ev.doc_standard, ev.func_achieve, ev.total_score))

    data_rows.sort(key=lambda r: r[4], reverse=True)
    data1 = [["学生", "代码质量", "文档规范", "功能实现", "总分", "排名"]]
    for i, row in enumerate(data_rows):
        data1.append([str(x) for x in list(row) + [i + 1]])

    t1 = Table(data1)
    t1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#409EFF")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f5f7fa")),
        ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#e4e7ed")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(t1)
    elements.append(Spacer(1, 30))

    elements.append(Paragraph("逻辑漏洞汇总", ParagraphStyle("Subtitle", fontName=FONT_BOLD, fontSize=14, spaceAfter=10)))
    data2 = [["学生", "漏洞位置", "类型", "漏洞描述", "修复建议"]]
    for s in submissions:
        ev_result = await db.execute(select(Evaluation).where(Evaluation.submission_id == s.id))
        ev = ev_result.scalar_one_or_none()
        if ev and ev.vulnerabilities:
            vulns = json.loads(ev.vulnerabilities)
            for v in vulns:
                data2.append([s.student_name or "未知", v.get("location", ""), v.get("type", ""), v.get("description", ""), v.get("suggestion", "")])

    t2 = Table(data2)
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f56c6c")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("BACKGROUND", (0, 1), (-1, -1), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#e4e7ed")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(t2)

    doc.build(elements)
    return FileResponse(
        str(output_path),
        filename=f"实训评价报告_项目{project_id}.pdf",
        media_type="application/pdf",
    )


@router.get("/excel/submission/{submission_id}")
async def export_submission_excel(
    submission_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    import openpyxl

    result = await db.execute(select(Submission).where(Submission.id == submission_id))
    submission = result.scalar_one_or_none()
    if not submission:
        raise HTTPException(status_code=404, detail="提交记录不存在")

    ev_result = await db.execute(select(Evaluation).where(Evaluation.submission_id == submission_id))
    ev = ev_result.scalar_one_or_none()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "个人评价报告"
    ws.append(["个人实训评价报告"])
    ws.append([])
    ws.append(["文件名", submission.file_name])
    ws.append(["学生", submission.student_name])
    ws.append(["提交时间", submission.upload_time.strftime("%Y-%m-%d %H:%M") if submission.upload_time else ""])
    ws.append([])
    ws.append(["维度", "得分"])
    if ev:
        ws.append(["代码质量", ev.code_quality])
        ws.append(["文档规范", ev.doc_standard])
        ws.append(["功能实现", ev.func_achieve])
        ws.append(["总分", ev.total_score])
        ws.append(["\n反馈意见"])
        ws.append([ev.feedback])
        if ev.vulnerabilities:
            ws.append([])
            ws.append(["漏洞位置", "类型", "描述", "建议"])
            for v in json.loads(ev.vulnerabilities):
                ws.append([v.get("location", ""), v.get("type", ""), v.get("description", ""), v.get("suggestion", "")])
    else:
        ws.append(["尚未评价"])

    safe_name = f"report_{submission.file_name}_excel.xlsx"
    output_path = UPLOAD_DIR / safe_name
    wb.save(str(output_path))
    return FileResponse(
        str(output_path),
        filename=f"个人评价报告_{submission.file_name}.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@router.get("/pdf/submission/{submission_id}")
async def export_submission_pdf(
    submission_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
        FONT = 'STSong-Light'
        FONT_BOLD = 'STSong-Light'
    except ImportError:
        return {"error": "reportlab 未安装，请运行: pip install reportlab"}

    result = await db.execute(select(Submission).where(Submission.id == submission_id))
    submission = result.scalar_one_or_none()
    if not submission:
        raise HTTPException(status_code=404, detail="提交记录不存在")

    ev_result = await db.execute(select(Evaluation).where(Evaluation.submission_id == submission_id))
    ev = ev_result.scalar_one_or_none()

    safe_name = f"report_{submission.file_name}_pdf.pdf"
    output_path = UPLOAD_DIR / safe_name
    doc = SimpleDocTemplate(str(output_path), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm)
    elements = []

    title_style = ParagraphStyle("CustomTitle", fontName=FONT_BOLD, fontSize=18, alignment=1, spaceAfter=20)
    elements.append(Paragraph("个人实训评价报告", title_style))
    style = ParagraphStyle("DateStyle", fontName=FONT, fontSize=10, alignment=1, spaceAfter=20, textColor=colors.grey)
    elements.append(Paragraph(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}", style))
    elements.append(Spacer(1, 10))

    info = [
        ["项目", f"{submission.file_name}"],
        ["学生", submission.student_name or "未知"],
        ["提交时间", submission.upload_time.strftime("%Y-%m-%d %H:%M") if submission.upload_time else ""],
    ]
    t_info = Table(info)
    t_info.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), FONT),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#e4e7ed")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(t_info)
    elements.append(Spacer(1, 20))

    if ev:
        data = [["维度", "得分"]]
        data.append(["代码质量", str(ev.code_quality)])
        data.append(["文档规范", str(ev.doc_standard)])
        data.append(["功能实现", str(ev.func_achieve)])
        data.append(["总分", str(ev.total_score)])
        t1 = Table(data)
        t1.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#409EFF")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
            ("FONTNAME", (0, 1), (-1, -1), FONT),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f5f7fa")),
            ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#e4e7ed")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        elements.append(t1)
        elements.append(Spacer(1, 15))

        fb_style = ParagraphStyle("FB", fontName=FONT, fontSize=10, spaceAfter=15)
        elements.append(Paragraph("反馈意见", ParagraphStyle("Sub", fontName=FONT_BOLD, fontSize=14, spaceAfter=10)))
        elements.append(Paragraph(ev.feedback or "无", fb_style))

        if ev.vulnerabilities:
            elements.append(Spacer(1, 10))
            elements.append(Paragraph("逻辑漏洞", ParagraphStyle("Sub2", fontName=FONT_BOLD, fontSize=14, spaceAfter=10)))
            vuln_data = [["位置", "类型", "描述", "建议"]]
            for v in json.loads(ev.vulnerabilities):
                vuln_data.append([v.get("location", ""), v.get("type", ""), v.get("description", ""), v.get("suggestion", "")])
            t2 = Table(vuln_data)
            t2.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f56c6c")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
                ("FONTNAME", (0, 1), (-1, -1), FONT),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#e4e7ed")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            elements.append(t2)
    else:
        no_eval_style = ParagraphStyle("NoEval", fontName=FONT, fontSize=12, alignment=1, spaceAfter=20)
        elements.append(Paragraph("该提交尚未被评价", no_eval_style))

    doc.build(elements)
    return FileResponse(
        str(output_path),
        filename=f"个人评价报告_{submission.file_name}.pdf",
        media_type="application/pdf",
    )
