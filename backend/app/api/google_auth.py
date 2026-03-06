from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from authlib.integrations.starlette_client import OAuth
from app.core.config import settings
from app.core.database import get_db
from app.core.security import create_access_token
import uuid
from datetime import datetime

router = APIRouter(tags=["google-auth"])

oauth = OAuth()
oauth.register(
    name='google',
    client_id=settings.GMAIL_CLIENT_ID,
    client_secret=settings.GMAIL_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile https://www.googleapis.com/auth/gmail.readonly'
    }
)

@router.get("/auth/google")
async def google_login(request: Request):
    redirect_uri = "http://127.0.0.1:8000/auth/google/callback"
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/auth/google/callback")
async def google_callback(request: Request):
    try:
        token = await oauth.google.authorize_access_token(request)
        user_info = token.get('userinfo')
        if not user_info:
            raise HTTPException(status_code=400, detail="Could not get user info from Google")

        db = get_db()
        email = user_info['email']
        name = user_info.get('name', email.split('@')[0])

        # Find or create user
        existing = await db.users.find_one({"email": email})
        if existing:
            user_id = str(existing["_id"])
        else:
            user_id = str(uuid.uuid4())
            await db.users.insert_one({
                "_id": user_id,
                "email": email,
                "name": name,
                "password": None,  # Google users have no password
                "google_id": user_info.get('sub'),
                "created_at": datetime.utcnow()
            })

        # Store Gmail token for later use
        await db.users.update_one(
            {"_id": user_id},
            {"$set": {"gmail_token": dict(token)}}
        )

        # Create JWT and redirect to frontend
        jwt_token = create_access_token({
            "sub": user_id,
            "email": email,
            "name": name
        })

        # Redirect to frontend with token
        frontend_url = f"http://localhost:3000/auth/callback?token={jwt_token}&user_id={user_id}&name={name}&email={email}"
        return RedirectResponse(url=frontend_url)

    except Exception as e:
        return RedirectResponse(url=f"http://localhost:3000?error=google_auth_failed")
