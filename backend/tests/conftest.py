import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


class FakeCursor:
    def __init__(self, data):
        self._data = list(data)

    def skip(self, n):
        self._data = self._data[n:]
        return self

    def limit(self, n):
        self._data = self._data[:n]
        return self

    async def to_list(self, length=None):
        return self._data


class FakeCollection:
    def __init__(self, name):
        self.name = name
        self.data = []

    def _matches(self, item, query):
        return all(item.get(k) == v for k, v in query.items())

    async def find_one(self, query):
        for item in self.data:
            if self._matches(item, query):
                return item
        return None

    async def insert_one(self, doc):
        self.data.append(doc)
        return type("InsertResult", (), {"inserted_id": doc.get("_id")})()

    async def update_one(self, query, update):
        for item in self.data:
            if self._matches(item, query):
                if "$set" in update:
                    item.update(update["$set"])
                return type("UpdateResult", (), {"modified_count": 1})()
        return type("UpdateResult", (), {"modified_count": 0})()

    async def find(self, query):
        return FakeCursor(item for item in self.data if self._matches(item, query))


class FakeDB:
    def __init__(self):
        self.users = FakeCollection("users")
        self.threads = FakeCollection("threads")
        self.tasks = FakeCollection("tasks")


@pytest.fixture
def fake_db():
    return FakeDB()


@pytest.fixture
def patch_db(monkeypatch, fake_db):
    from app.api import auth, emails
    from app.core import database
    from app.services import email_processor

    monkeypatch.setattr(database, "db", fake_db)
    monkeypatch.setattr(auth, "get_db", lambda: fake_db)
    monkeypatch.setattr(emails, "get_db", lambda: fake_db)
    monkeypatch.setattr(email_processor, "get_db", lambda: fake_db)
    return fake_db


@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    from app.main import app

    return TestClient(app)
