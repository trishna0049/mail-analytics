from fastapi import APIRouter, Depends
from app.core.database import get_db
from app.api.auth import get_current_user

router = APIRouter(tags=["search"])


@router.get("/")
async def search_emails(
    query: str,
    current_user: dict = Depends(get_current_user)
):
    db = get_db()

    results = await db.threads.find(
        {
            "user_id": current_user["user_id"],
            "$text": {"$search": query}
        }
    ).to_list(length=20)

    for r in results:
        r["id"] = str(r.get("_id", ""))
        r.pop("_id", None)

    return results