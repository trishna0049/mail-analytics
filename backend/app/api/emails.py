from fastapi import APIRouter, HTTPException, Depends
from app.api.auth import get_current_user
from app.core.database import get_db
from app.services.email_processor import process_thread
from app.models.email import EmailThread

router = APIRouter(tags=["emails"])

@router.post("/threads")
async def create_thread(
    thread: EmailThread,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()
    thread_dict = thread.dict()
    thread_dict["user_id"] = current_user["user_id"]
    thread_dict["_id"] = thread.thread_id
    await db.threads.insert_one(thread_dict)
    return {"message": "Thread saved", "thread_id": thread.thread_id}

@router.get("/threads")
async def get_threads(
    skip: int = 0,
    limit: int = 20,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()
    threads = await db.threads.find(
        {"user_id": current_user["user_id"]}
    ).skip(skip).limit(limit).to_list(length=limit)
    for t in threads:
        t["id"] = str(t.get("_id", ""))
        t.pop("_id", None)
    return threads

@router.get("/threads/{thread_id}")
async def get_thread(
    thread_id: str,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()
    thread = await db.threads.find_one({
        "thread_id": thread_id,
        "user_id": current_user["user_id"]
    })
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    thread["id"] = str(thread.get("_id", ""))
    thread.pop("_id", None)
    return thread

@router.post("/threads/{thread_id}/process")
async def process_email_thread(
    thread_id: str,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()
    thread = await db.threads.find_one({
        "thread_id": thread_id,
        "user_id": current_user["user_id"]
    })
    if not thread:
        raise HTTPException(status_code=404, detail="Thread not found")
    result = await process_thread(
        thread_id,
        current_user["user_id"],
        thread.get("messages", []),
        thread.get("subject", "")
    )
    return {"message": "Thread processed", "result": result}
