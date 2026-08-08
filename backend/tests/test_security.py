import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.api.auth import get_current_user


@pytest.mark.anyio
async def test_protected_email_route_requires_authentication():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.get("/emails/threads")

    assert response.status_code == 401


@pytest.mark.anyio
async def test_authenticated_user_can_access_email_routes(monkeypatch):
    class FakeThreads:
        def find(self, query):
            class FakeCursor:
                def skip(self, value):
                    return self

                def limit(self, value):
                    return self

                async def to_list(self, length):
                    return [
                        {
                            "_id": "thread-001",
                            "thread_id": "thread-001",
                            "user_id": "user-001",
                            "messages": []
                        }
                    ]

            return FakeCursor()

    class FakeDB:
        threads = FakeThreads()

    monkeypatch.setattr(
        "app.api.emails.get_db",
        lambda: FakeDB()
    )

    async def fake_current_user():
        return {
            "user_id": "user-001",
            "email": "user@example.com",
            "name": "Test User"
        }

    app.dependency_overrides[get_current_user] = fake_current_user

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/emails/threads")

        assert response.status_code == 200

        data = response.json()

        assert len(data) == 1
        assert data[0]["user_id"] == "user-001"

    finally:
        app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_user_cannot_access_another_users_thread(monkeypatch):
    class FakeThreads:
        async def find_one(self, query):
            assert query["user_id"] == "user-001"

            return None

    class FakeDB:
        threads = FakeThreads()

    monkeypatch.setattr(
        "app.api.emails.get_db",
        lambda: FakeDB()
    )

    async def fake_current_user():
        return {
            "user_id": "user-001",
            "email": "user@example.com",
            "name": "Test User"
        }

    app.dependency_overrides[get_current_user] = fake_current_user

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get(
                "/emails/threads/thread-owned-by-someone-else"
            )

        assert response.status_code == 404

    finally:
        app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_tasks_require_authentication():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.get("/tasks/")

    assert response.status_code == 401


@pytest.mark.anyio
async def test_authenticated_user_can_access_own_tasks(monkeypatch):
    class FakeCursor:
        async def to_list(self, length):
            return [
                {
                    "_id": "task-001",
                    "user_id": "user-001",
                    "description": "Finish project",
                    "status": "pending"
                }
            ]

    class FakeTasks:
        def find(self, query):
            assert query["user_id"] == "user-001"
            return FakeCursor()

    class FakeDB:
        tasks = FakeTasks()

    monkeypatch.setattr(
        "app.api.tasks.get_db",
        lambda: FakeDB()
    )

    async def fake_current_user():
        return {
            "user_id": "user-001",
            "email": "user@example.com",
            "name": "Test User"
        }

    app.dependency_overrides[get_current_user] = fake_current_user

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/tasks/")

        assert response.status_code == 200

        data = response.json()

        assert len(data) == 1
        assert data[0]["user_id"] == "user-001"

    finally:
        app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_user_cannot_modify_another_users_task(monkeypatch):
    class FakeResult:
        matched_count = 0

    class FakeTasks:
        async def update_one(self, query, update):
            assert query["user_id"] == "user-001"
            return FakeResult()

    class FakeDB:
        tasks = FakeTasks()

    monkeypatch.setattr(
        "app.api.tasks.get_db",
        lambda: FakeDB()
    )

    async def fake_current_user():
        return {
            "user_id": "user-001",
            "email": "user@example.com",
            "name": "Test User"
        }

    app.dependency_overrides[get_current_user] = fake_current_user

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.patch(
                "/tasks/task-owned-by-user-002",
                json={"status": "completed"}
            )

        assert response.status_code == 404

    finally:
        app.dependency_overrides.clear()


@pytest.mark.anyio
async def test_search_requires_authentication():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        response = await client.get(
            "/search/",
            params={"query": "proposal"}
        )

    assert response.status_code == 401


@pytest.mark.anyio
async def test_search_only_returns_current_users_data(monkeypatch):
    class FakeCursor:
        async def to_list(self, length):
            return [
                {
                    "_id": "thread-001",
                    "thread_id": "thread-001",
                    "user_id": "user-001",
                    "subject": "Project Proposal"
                }
            ]

    class FakeThreads:
        def find(self, query):
            assert query["user_id"] == "user-001"
            assert "$text" in query
            assert query["$text"]["$search"] == "proposal"
            return FakeCursor()

    class FakeDB:
        threads = FakeThreads()

    monkeypatch.setattr(
        "app.api.search.get_db",
        lambda: FakeDB()
    )

    async def fake_current_user():
        return {
            "user_id": "user-001",
            "email": "user@example.com",
            "name": "Test User"
        }

    app.dependency_overrides[get_current_user] = fake_current_user

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get(
                "/search/",
                params={"query": "proposal"}
            )

        assert response.status_code == 200

        data = response.json()

        assert len(data) == 1
        assert data[0]["user_id"] == "user-001"

    finally:
        app.dependency_overrides.clear()
