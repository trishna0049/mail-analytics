from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class Task(BaseModel):
    id: Optional[str] = None
    thread_id: str
    user_id: str
    description: str
    owner: Optional[str] = None
    deadline: Optional[str] = None
    priority: str = "medium"
    status: str = "pending"
    created_at: datetime = Field(default_factory=datetime.utcnow)

class TaskUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    deadline: Optional[str] = None
    owner: Optional[str] = None
