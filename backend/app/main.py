from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from app.core.database import connect_db, close_db
from app.api import emails, tasks, search, auth
from app.api.google_auth import router as google_router
from app.core.config import settings

app = FastAPI(title="MailMind API", version="1.0.0")

# Session middleware required for Google OAuth
app.add_middleware(SessionMiddleware, secret_key=settings.SECRET_KEY)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000", "http://127.0.0.1:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    await connect_db()

@app.on_event("shutdown")
async def shutdown():
    await close_db()

app.include_router(auth.router, prefix="/auth")
app.include_router(google_router)
app.include_router(emails.router, prefix="/emails")
app.include_router(tasks.router, prefix="/tasks")
app.include_router(search.router, prefix="/search")

@app.get("/")
def root():
    return {"message": "MailMind API is running ✅"}
