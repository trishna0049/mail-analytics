from fastapi import APIRouter
from app.core.database import get_db

router = APIRouter(tags=["search"])

@router.get("/")
async def search_emails(query: str, user_id: str):
    db = get_db()
    results = await db.threads.find(
        {"user_id": user_id, "$text": {"$search": query}}
    ).to_list(length=20)
    for r in results:
        r["id"] = str(r.get("_id", ""))
        r.pop("_id", None)
    return results
