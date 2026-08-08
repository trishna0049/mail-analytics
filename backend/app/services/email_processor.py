from app.ml.task_extractor import TaskExtractor
from app.ml.knowledge_extractor import KnowledgeExtractor
from app.ml.summarizer import ThreadSummarizer
from app.ml.priority_classifier import PriorityClassifier
from app.core.database import get_db
from datetime import datetime
import uuid

task_extractor = TaskExtractor()
knowledge_extractor = KnowledgeExtractor()

def get_summarizer():
    return ThreadSummarizer.get_instance()

def get_priority_classifier():
    return PriorityClassifier.get_instance()

def extract_subject(messages: list, thread_subject: str = "") -> str:
    if isinstance(thread_subject, str) and thread_subject.strip():
        return thread_subject.strip()

    for message in messages:
        if not isinstance(message, dict):
            continue

        subject = message.get("subject")
        if isinstance(subject, str) and subject.strip():
            return subject.strip()

        headers = message.get("headers")
        if isinstance(headers, dict):
            header_subject = headers.get("subject") or headers.get("Subject")
            if isinstance(header_subject, str) and header_subject.strip():
                return header_subject.strip()

    return ""

async def process_thread(thread_id: str, user_id: str, messages: list, thread_subject: str = "") -> dict:
    db = get_db()

    combined_text = " ".join([
        m.get("body", "")
        for m in messages
        if isinstance(m, dict)
    ])

    tasks = task_extractor.extract_tasks(combined_text)
    knowledge = knowledge_extractor.extract(combined_text)

    summarizer = get_summarizer()
    summary = summarizer.summarize_thread(messages)

    classifier = get_priority_classifier()

    subject = extract_subject(messages, thread_subject)

    priority_result = classifier.classify(
        subject=subject,
        body=combined_text
    )

    priority = priority_result["priority"]
    priority_scores = priority_result["scores"]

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
        "summary": summary,
        "priority": priority,
        "priority_scores": priority_scores,
        "decisions": knowledge["decisions"],
        "questions": knowledge["questions"],
        "is_meeting": knowledge["meeting"] is not None,
        "meeting_details": knowledge["meeting"],
        "task_ids": task_ids,
        "processed": True,
        "processed_at": datetime.utcnow()
    }

    await db.threads.update_one(
        {"thread_id": thread_id},
        {"$set": update}
    )

    return {
        "summary": summary,
        "priority": priority,
        "priority_scores": priority_scores,
        "tasks": tasks,
        "decisions": knowledge["decisions"],
        "questions": knowledge["questions"],
        "meeting": knowledge["meeting"]
    }
