from fastapi import APIRouter, HTTPException, Depends
from app.core.database import get_db
from app.models.task import TaskUpdate
from app.api.auth import get_current_user

router = APIRouter(tags=["tasks"])


@router.get("/")
async def get_tasks(
    status: str = None,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()

    query = {"user_id": current_user["user_id"]}

    if status:
        query["status"] = status

    tasks = await db.tasks.find(query).to_list(length=100)

    for t in tasks:
        t["id"] = str(t.get("_id", ""))
        t.pop("_id", None)

    return tasks


@router.patch("/{task_id}")
async def update_task(
    task_id: str,
    update: TaskUpdate,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()

    update_data = {
        k: v for k, v in update.dict().items()
        if v is not None
    }

    result = await db.tasks.update_one(
        {
            "_id": task_id,
            "user_id": current_user["user_id"]
        },
        {"$set": update_data}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Task updated"}


@router.delete("/{task_id}")
async def delete_task(
    task_id: str,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()

    result = await db.tasks.delete_one({
        "_id": task_id,
        "user_id": current_user["user_id"]
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return {"message": "Task deleted"}