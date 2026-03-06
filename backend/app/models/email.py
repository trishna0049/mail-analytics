from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class EmailMessage(BaseModel):
    id: str
    thread_id: str
    sender: str
    recipients: List[str]
    subject: str
    body: str
    timestamp: datetime

class EmailThread(BaseModel):
    thread_id: str
    user_id: str
    messages: List[EmailMessage] = []
    priority: Optional[str] = None
    summary: Optional[str] = None
    decisions: List[str] = []
    questions: List[str] = []
    is_meeting: Optional[bool] = False
    meeting_details: Optional[dict] = None
    processed: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
