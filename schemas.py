from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
class JournalEntryCreate(BaseModel):
    text: str
class Emotion(BaseModel):
    label: str
    confidence: float
class JournalEntryResponse(BaseModel):
    id: int
    text: str
    emotions: List[Emotion]
    created_at: datetime  
    class config:
        orm_mode=True
          


