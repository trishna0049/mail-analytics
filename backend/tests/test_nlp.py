from app.ml.task_extractor import TaskExtractor
from app.ml.knowledge_extractor import KnowledgeExtractor


def test_task_and_decision_extraction():
    task_extractor = TaskExtractor()
    knowledge_extractor = KnowledgeExtractor()

    text = (
        "John needs to finalize the project proposal by tomorrow. "
        "We agreed to proceed with the proposal."
    )

    tasks = task_extractor.extract_tasks(text)
    knowledge = knowledge_extractor.extract(text)

    assert len(tasks) >= 1
    assert "finalize" in tasks[0]["description"].lower()
    assert tasks[0]["owner"] == "John"
    assert tasks[0]["deadline"] is not None

    assert len(knowledge["decisions"]) >= 1
    assert "agreed" in knowledge["decisions"][0].lower()
