import pytest
from httpx import AsyncClient


class TestSubmission:
    async def _register_and_login(self, client: AsyncClient, username: str, role: str = "student") -> str:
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

    async def test_get_submissions(self, client: AsyncClient):
        token = await self._register_and_login(client, "sub1")
        resp = await client.get("/api/submissions", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data
        assert "total" in data

    async def test_submission_not_found(self, client: AsyncClient):
        token = await self._register_and_login(client, "sub2")
        resp = await client.get("/api/submissions/9999", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 404
