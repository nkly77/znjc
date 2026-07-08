import pytest
from httpx import AsyncClient


class TestEvaluate:
    async def _register_and_login(self, client: AsyncClient, username: str, role: str = "teacher") -> str:
        await client.post("/api/register", json={
            "username": username,
            "password": "pass123",
            "role": role,
        })
        resp = await client.post("/api/login", json={
            "username": username,
            "password": "pass123",
            "role": role,
        })
        return resp.json()["token"]

    async def test_upload_file(self, client: AsyncClient):
        token = await self._register_and_login(client, "stu1", "student")
        resp = await client.post(
            "/api/upload",
            files={"file": ("test.py", b"print('hello')")},
            data={"project_id": 1, "student_name": "测试"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert data["id"] > 0

    async def test_evaluate_requires_teacher(self, client: AsyncClient):
        token = await self._register_and_login(client, "stu2", "student")
        resp = await client.post("/api/evaluate", json={
            "submission_id": 1,
            "criteria": {"weights": {"code_quality": 0.4, "doc_standard": 0.3, "func_achieve": 0.3}},
        }, headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 403

    async def test_evaluate_flow(self, client: AsyncClient):
        stu_token = await self._register_and_login(client, "stu3", "student")
        upload_resp = await client.post(
            "/api/upload",
            files={"file": ("main.py", b"import os\nprint(os.name)")},
            data={"project_id": 1},
            headers={"Authorization": f"Bearer {stu_token}"},
        )
        sub_id = upload_resp.json()["id"]

        teacher_token = await self._register_and_login(client, "teacher1", "teacher")
        resp = await client.post("/api/evaluate", json={
            "submission_id": sub_id,
            "criteria": {"weights": {"code_quality": 0.4, "doc_standard": 0.3, "func_achieve": 0.3}},
        }, headers={"Authorization": f"Bearer {teacher_token}"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["code_quality"] > 0
        assert data["total_score"] > 0
        assert data["ai_enabled"] is False

    async def test_evaluate_ai_fallback(self, client: AsyncClient):
        stu_token = await self._register_and_login(client, "stu4", "student")
        upload_resp = await client.post(
            "/api/upload",
            files={"file": ("calc.py", b"def add(a, b):\n    return a + b")},
            data={"project_id": 1},
            headers={"Authorization": f"Bearer {stu_token}"},
        )
        sub_id = upload_resp.json()["id"]

        teacher_token = await self._register_and_login(client, "teacher2", "teacher")
        resp = await client.post("/api/evaluate", json={
            "submission_id": sub_id,
            "criteria": {"weights": {"code_quality": 0.4, "doc_standard": 0.3, "func_achieve": 0.3}},
        }, headers={"Authorization": f"Bearer {teacher_token}"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["code_quality"] > 0
        assert data["ai_enabled"] is False
        assert data["complexity"] >= 0
