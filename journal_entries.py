from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import JournalEntry, User
from auth import get_current_user
from transformers import pipeline

router = APIRouter(prefix="/entries", tags=["Journal Entries"])

sentiment_analyzer = pipeline("sentiment-analysis")


class JournalCreate(BaseModel):
    text: str


class EmotionScore(BaseModel):
    label: str
    confidence: float


class JournalResponse(BaseModel):
    id: int
    text: str
    emotions: List[EmotionScore]
    created_at: datetime
    user_id: int

    class Config:
        from_attributes = True


@router.post("/", response_model=JournalResponse)
async def create_entry(
    entry: JournalCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = sentiment_analyzer(entry.text)[0]
    emotions = [
        {"label": result["label"], "confidence": round(result["score"], 4)}
    ]

    db_entry = JournalEntry(
        text=entry.text,
        emotions=emotions,
        user_id=current_user.id,
        primary_emotion=result["label"],
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry


@router.get("/", response_model=List[JournalResponse])
async def get_entries(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entries = (
        db.query(JournalEntry)
        .filter(
            JournalEntry.user_id == current_user.id,
            JournalEntry.is_deleted == False,
        )
        .order_by(JournalEntry.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return entries


@router.get("/{entry_id}", response_model=JournalResponse)
async def get_entry(
    entry_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = (
        db.query(JournalEntry)
        .filter(
            JournalEntry.id == entry_id,
            JournalEntry.user_id == current_user.id,
            JournalEntry.is_deleted == False,
        )
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    return entry


@router.delete("/{entry_id}")
async def delete_entry(
    entry_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = (
        db.query(JournalEntry)
        .filter(
            JournalEntry.id == entry_id,
            JournalEntry.user_id == current_user.id,
        )
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")

    entry.is_deleted = True
    entry.updated_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Entry deleted successfully"}