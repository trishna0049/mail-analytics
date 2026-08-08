import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.api.auth import router


@pytest.mark.anyio
async def test_register_and_login_returns_jwt(monkeypatch):
    users = {}

    class FakeCollection:
        async def find_one(self, query):
            return users.get(query.get("email"))

        async def insert_one(self, document):
            users[document["email"]] = document

    class FakeDB:
        users = FakeCollection()

    monkeypatch.setattr(
        "app.api.auth.get_db",
        lambda: FakeDB()
    )

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:

        register_response = await client.post(
            "/auth/register",
            json={
                "email": "test@example.com",
                "name": "Test User",
                "password": "TestPassword123!"
            }
        )

        assert register_response.status_code == 200

        register_data = register_response.json()

        assert "access_token" in register_data
        assert register_data["token_type"] == "bearer"
        assert register_data["email"] == "test@example.com"
        assert register_data["name"] == "Test User"

        login_response = await client.post(
            "/auth/login",
            data={
                "username": "test@example.com",
                "password": "TestPassword123!"
            }
        )

        assert login_response.status_code == 200

        login_data = login_response.json()

        assert "access_token" in login_data
        assert login_data["token_type"] == "bearer"
        assert login_data["email"] == "test@example.com"

        assert login_data["access_token"]
