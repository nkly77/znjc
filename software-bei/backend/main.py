from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database import init_db
from routers.auth_router import router as auth_router
from routers.user_router import router as user_router
from routers.submission_router import router as submission_router
from routers.evaluate_router import router as evaluate_router
from routers.report_router import router as report_router
from routers.project_router import router as project_router
from routers.dashboard_router import router as dashboard_router
from routers.audit_router import router as audit_router
from routers.config_router import router as config_router
from routers.plagiarism_router import router as plagiarism_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    from database import get_db
    from auth import hash_password
    from models import User, UserRole, Project
    from sqlalchemy import select, text
    async for db in get_db():
        try:
            await db.execute(text("ALTER TABLE submissions ADD COLUMN git_url VARCHAR(500) DEFAULT ''"))
            await db.execute(text("ALTER TABLE submissions ADD COLUMN source_type VARCHAR(20) DEFAULT 'file'"))
            await db.commit()
        except Exception:
            await db.rollback()

        result = await db.execute(select(User).where(User.username == "admin"))
        if not result.scalar_one_or_none():
            admin = User(
                username="admin",
                password_hash=hash_password("admin123"),
                role=UserRole.admin,
                email="admin@example.com",
                student_id="ADMIN001",
            )
            db.add(admin)
            await db.commit()
            print("默认管理员已创建: admin / admin123")

        proj = await db.execute(select(Project).where(Project.id == 1))
        if not proj.scalar_one_or_none():
            db.add(Project(name="默认实训项目", description="系统默认项目"))
            await db.commit()
            print("默认项目已创建")
        break
    yield


app = FastAPI(title="实训教学评价系统", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(submission_router)
app.include_router(evaluate_router)
app.include_router(report_router)
app.include_router(project_router)
app.include_router(config_router)
app.include_router(dashboard_router)
app.include_router(audit_router)
app.include_router(plagiarism_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
