from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class User(BaseModel):
    id: Optional[str] = None
    email: str
    name: str
    gmail_token: Optional[dict] = None
    outlook_token: Optional[dict] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
