from app.ml.task_extractor import TaskExtractor
from app.ml.knowledge_extractor import KnowledgeExtractor
from app.core.database import get_db
from datetime import datetime
import uuid

task_extractor = TaskExtractor()
knowledge_extractor = KnowledgeExtractor()

async def process_thread(thread_id: str, user_id: str, messages: list) -> dict:
    db = get_db()
    combined_text = " ".join([m.get("body", "") for m in messages])
    tasks = task_extractor.extract_tasks(combined_text)
    knowledge = knowledge_extractor.extract(combined_text)

    task_ids = []
    for task in tasks:
        task_doc = {
            "_id": str(uuid.uuid4()),
            "thread_id": thread_id,
            "user_id": user_id,
            "description": task["description"],
            "owner": task.get("owner"),
            "deadline": task.get("deadline"),
            "priority": task.get("priority", "medium"),
            "status": "pending",
            "created_at": datetime.utcnow()
        }
        await db.tasks.insert_one(task_doc)
        task_ids.append(task_doc["_id"])

    update = {
        "decisions": knowledge["decisions"],
        "questions": knowledge["questions"],
        "is_meeting": knowledge["meeting"] is not None,
        "meeting_details": knowledge["meeting"],
        "task_ids": task_ids,
        "processed": True,
        "processed_at": datetime.utcnow()
    }
    await db.threads.update_one({"thread_id": thread_id}, {"$set": update})
    return {"tasks": tasks, "decisions": knowledge["decisions"], "questions": knowledge["questions"], "meeting": knowledge["meeting"]}
