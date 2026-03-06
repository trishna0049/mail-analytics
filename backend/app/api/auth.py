from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token, decode_token
import uuid
from datetime import datetime

router = APIRouter(tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

class RegisterRequest(BaseModel):
    email: str
    name: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: str
    name: str
    email: str

async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = decode_token(token)
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"user_id": user_id, "email": payload.get("email"), "name": payload.get("name")}
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@router.post("/register", response_model=TokenResponse)
async def register(req: RegisterRequest):
    db = get_db()
    existing = await db.users.find_one({"email": req.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user_id = str(uuid.uuid4())
    user_doc = {
        "_id": user_id,
        "email": req.email,
        "name": req.name,
        "password": hash_password(req.password),
        "created_at": datetime.utcnow()
    }
    await db.users.insert_one(user_doc)
    token = create_access_token({"sub": user_id, "email": req.email, "name": req.name})
    return {"access_token": token, "token_type": "bearer", "user_id": user_id, "name": req.name, "email": req.email}

@router.post("/login", response_model=TokenResponse)
async def login(form: OAuth2PasswordRequestForm = Depends()):
    db = get_db()
    user = await db.users.find_one({"email": form.username})
    if not user or not verify_password(form.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token({"sub": str(user["_id"]), "email": user["email"], "name": user["name"]})
    return {"access_token": token, "token_type": "bearer", "user_id": str(user["_id"]), "name": user["name"], "email": user["email"]}

@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user
