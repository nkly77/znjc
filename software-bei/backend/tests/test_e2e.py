import pytest
from httpx import AsyncClient


class TestE2E:
    """End-to-end API flow tests"""

    async def _register(self, client: AsyncClient, username: str, password: str = "pass123", role: str = "student"):
        return await client.post("/api/register", json={
            "username": username, "password": password, "role": role,
        })

    async def _login(self, client: AsyncClient, username: str, password: str = "pass123", role: str = "student"):
        resp = await client.post("/api/login", json={
            "username": username, "password": password, "role": role,
        })
        return resp.json().get("token", "")

    async def _create_admin(self, client: AsyncClient):
        return await self._register(client, "e2eadmin", "admin123", "admin")

    async def test_full_student_flow(self, client: AsyncClient):
        """Complete student flow: register -> upload -> check submission exists"""
        await self._register(client, "e2estu1")
        token = await self._login(client, "e2estu1")
        assert token, "Should get auth token"

        # Upload file
        upload_resp = await client.post(
            "/api/upload",
            files={"file": ("hello.py", b"def hello():\n    print('hello')\n\nhello()")},
            data={"project_id": 1},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert upload_resp.status_code == 200
        data = upload_resp.json()
        assert data["success"] is True
        assert data["id"] > 0
        sub_id = data["id"]

        # Verify submission appears in list
        list_resp = await client.get(
            "/api/submissions",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert list_resp.status_code == 200
        items = list_resp.json()["items"]
        ids = [s["id"] for s in items]
        assert sub_id in ids

        # Check submission detail
        detail_resp = await client.get(
            f"/api/submissions/{sub_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert detail_resp.status_code == 200
        assert detail_resp.json()["fileName"] == "hello.py"

    async def test_full_evaluate_flow(self, client: AsyncClient):
        """Complete evaluate flow: admin creates project -> teacher evaluates"""
        # Register users
        await self._register(client, "e2eteacher", "pass123", "teacher")
        teacher_token = await self._login(client, "e2eteacher", "pass123", "teacher")

        await self._register(client, "e2estu2", "pass123", "student")
        stu_token = await self._login(client, "e2estu2", "pass123", "student")

        # Student uploads code with vulnerability
        upload_resp = await client.post(
            "/api/upload",
            files={"file": ("vuln.py", b'password = "secret123"\nprint(password)')},
            data={"project_id": 1},
            headers={"Authorization": f"Bearer {stu_token}"},
        )
        sub_id = upload_resp.json()["id"]

        # Teacher evaluates
        eval_resp = await client.post("/api/evaluate", json={
            "submission_id": sub_id,
            "criteria": {"weights": {"code_quality": 0.4, "doc_standard": 0.3, "func_achieve": 0.3}},
        }, headers={"Authorization": f"Bearer {teacher_token}"})
        assert eval_resp.status_code == 200
        result = eval_resp.json()
        assert result["total_score"] > 0
        assert result["code_quality"] > 0
        assert result["ai_score"] >= 0
        assert len(result["vulnerabilities"]) > 0
        has_pw_vuln = any("密码" in v["description"] or "password" in v["description"].lower() for v in result["vulnerabilities"])
        assert has_pw_vuln

        # Teacher saves subjective score
        score_resp = await client.post("/api/teacher-score", json={
            "submission_id": sub_id,
            "innovation": 4,
            "teamwork": 3,
            "completeness": 5,
            "manual": 85,
            "comment": "good work",
        }, headers={"Authorization": f"Bearer {teacher_token}"})
        assert score_resp.status_code == 200
        assert score_resp.json()["success"] is True

    async def test_pagination_and_search(self, client: AsyncClient):
        """Test pagination and search for submissions and users"""
        await self._register(client, "e2eadmin3", "admin123", "admin")
        admin_token = await self._login(client, "e2eadmin3", "admin123", "admin")

        # Upload multiple submissions as admin
        for i in range(5):
            await client.post(
                "/api/upload",
                files={"file": (f"file_{i}.py", b"x = 1")},
                data={"project_id": 1},
                headers={"Authorization": f"Bearer {admin_token}"},
            )

        # Test pagination
        page1 = await client.get(
            "/api/submissions",
            params={"page": 1, "page_size": 3},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        p1_data = page1.json()
        assert "items" in p1_data
        assert len(p1_data["items"]) <= 3
        assert p1_data["total"] >= 5
        assert p1_data["page"] == 1

        page2 = await client.get(
            "/api/submissions",
            params={"page": 2, "page_size": 3},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        p2_data = page2.json()
        assert p2_data["page"] == 2

        # Test search
        search_res = await client.get(
            "/api/submissions",
            params={"q": "file_0"},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert search_res.json()["total"] >= 1

        # Test user pagination
        users_res = await client.get(
            "/api/users",
            params={"page": 1, "page_size": 10},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert users_res.status_code == 200
        assert "total" in users_res.json()
        assert len(users_res.json()["data"]) > 0

    async def test_unauthorized_access(self, client: AsyncClient):
        """Test that unauthorized access is properly blocked"""
        await self._register(client, "e2estu3", "pass123", "student")
        stu_token = await self._login(client, "e2estu3", "pass123", "student")

        # Student should not access admin endpoints
        resp = await client.get("/api/users", headers={"Authorization": f"Bearer {stu_token}"})
        assert resp.status_code == 403

        # No token should be rejected
        resp = await client.get("/api/users")
        assert resp.status_code == 401

        # Teacher evaluates without auth
        resp = await client.post("/api/evaluate", json={"submission_id": 1, "criteria": {}})
        assert resp.status_code == 401

    async def test_audit_logging(self, client: AsyncClient):
        """Test that actions are logged"""
        await self._register(client, "e2eaudit", "pass123", "student")
        await self._login(client, "e2eaudit", "pass123", "student")

        await self._register(client, "e2eauditadmin", "admin123", "admin")
        admin_token = await self._login(client, "e2eauditadmin", "admin123", "admin")

        audit_resp = await client.get(
            "/api/audit/logs",
            params={"page": 1, "page_size": 10},
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert audit_resp.status_code == 200
        logs = audit_resp.json()
        assert logs["total"] > 0
        assert len(logs["items"]) > 0

        # Check login action was logged
        actions = [log["action"] for log in logs["items"]]
        assert any("登录" in a for a in actions)

    async def test_git_submission(self, client: AsyncClient):
        """Test Git URL submission"""
        await self._register(client, "e2egit", "pass123", "student")
        token = await self._login(client, "e2egit", "pass123", "student")

        resp = await client.post(
            "/api/submit-git",
            data={"project_id": 1, "git_url": "https://github.com/user/repo.git"},
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert data["sourceType"] == "git"

        # Verify appears in list
        list_resp = await client.get(
            "/api/submissions",
            headers={"Authorization": f"Bearer {token}"},
        )
        items = list_resp.json()["items"]
        git_subs = [s for s in items if s.get("sourceType") == "git"]
        assert len(git_subs) > 0
        assert "github.com" in git_subs[0].get("gitUrl", "")
