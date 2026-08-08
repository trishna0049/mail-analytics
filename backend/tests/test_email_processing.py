import pytest
from unittest.mock import AsyncMock

from app.services import email_processor


@pytest.mark.anyio
async def test_thread_processing():
    class FakeThreads:
        async def update_one(self, *args, **kwargs):
            return None

    class FakeTasks:
        async def insert_one(self, document):
            return None

    class FakeDB:
        threads = FakeThreads()
        tasks = FakeTasks()

    class FakeSummarizer:
        def summarize_thread(self, messages):
            return "The team agreed to proceed with the proposal."

    class FakePriorityClassifier:
        def classify(self, subject, body):
            return {
                "priority": "urgent",
                "scores": {
                    "urgent": 0.8,
                    "important": 0.15,
                    "informational": 0.05,
                },
            }

    email_processor.get_db = lambda: FakeDB()
    email_processor.get_summarizer = (
        lambda: FakeSummarizer()
    )
    email_processor.get_priority_classifier = (
        lambda: FakePriorityClassifier()
    )

    messages = [
        {
            "sender": "sarah@company.com",
            "subject": "Project Proposal",
            "body": (
                "John, please finalize the project proposal "
                "by tomorrow. We agreed to proceed with the proposal."
            ),
        }
    ]

    result = await email_processor.process_thread(
        thread_id="test-thread-001",
        user_id="test-user-001",
        messages=messages,
        thread_subject="Project Proposal",
    )

    assert result["summary"] == (
        "The team agreed to proceed with the proposal."
    )

    assert result["priority"] == "urgent"

    assert "priority_scores" in result
    assert result["priority_scores"]["urgent"] == 0.8

    assert len(result["tasks"]) >= 1
    assert "finalize" in result["tasks"][0]["description"].lower()

    assert len(result["decisions"]) >= 1
    assert "agreed" in result["decisions"][0].lower()
