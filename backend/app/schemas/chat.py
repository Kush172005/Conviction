from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str


class ChatCitation(BaseModel):
    source_type: str
    source_id: str
    snippet: str
    title: Optional[str] = None
    occurred_at: Optional[datetime] = None


class ChatResponse(BaseModel):
    answer: str
    citations: List[ChatCitation] = []
