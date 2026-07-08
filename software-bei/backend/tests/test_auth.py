import pytest
from httpx import AsyncClient


class TestAuth:
    async def test_health(self, client: AsyncClient):
        resp = await client.get("/api/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 200

    async def test_register(self, client: AsyncClient):
        resp = await client.post("/api/register", json={
            "username": "testuser",
            "password": "abc123",
            "role": "student",
            "email": "test@example.com",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 200

    async def test_register_duplicate(self, client: AsyncClient):
        await client.post("/api/register", json={
            "username": "dupuser",
            "password": "abc123",
            "role": "student",
        })
        resp = await client.post("/api/register", json={
            "username": "dupuser",
            "password": "abc123",
            "role": "student",
        })
        assert resp.status_code == 400

    async def test_register_weak_password(self, client: AsyncClient):
        resp = await client.post("/api/register", json={
            "username": "weakpw",
            "password": "123456",
            "role": "student",
        })
        assert resp.status_code == 422

    async def test_login_success(self, client: AsyncClient):
        await client.post("/api/register", json={
            "username": "loginuser",
            "password": "pass123",
            "role": "teacher",
        })
        resp = await client.post("/api/login", json={
            "username": "loginuser",
            "password": "pass123",
            "role": "teacher",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 200
        assert "token" in data
        assert data["role"] == "teacher"

    async def test_login_user_not_found(self, client: AsyncClient):
        resp = await client.post("/api/login", json={
            "username": "nobody",
            "password": "pass123",
            "role": "student",
        })
        data = resp.json()
        assert data["code"] == 404

    async def test_login_wrong_password(self, client: AsyncClient):
        await client.post("/api/register", json={
            "username": "wrongpw",
            "password": "pass123",
            "role": "student",
        })
        resp = await client.post("/api/login", json={
            "username": "wrongpw",
            "password": "wrong123",
            "role": "student",
        })
        assert resp.status_code == 400

    async def test_login_wrong_role(self, client: AsyncClient):
        await client.post("/api/register", json={
            "username": "roluser",
            "password": "pass123",
            "role": "student",
        })
        resp = await client.post("/api/login", json={
            "username": "roluser",
            "password": "pass123",
            "role": "teacher",
        })
        assert resp.status_code == 400
        assert "身份不匹配" in resp.json()["detail"]

    async def test_get_users_requires_admin(self, client: AsyncClient):
        await client.post("/api/register", json={
            "username": "normaluser",
            "password": "pass123",
            "role": "student",
        })
        login_resp = await client.post("/api/login", json={
            "username": "normaluser",
            "password": "pass123",
            "role": "student",
        })
        token = login_resp.json()["token"]
        resp = await client.get("/api/users", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 403
