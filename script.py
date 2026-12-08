from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from transformers import pipeline
from database import get_db
from models import JournalEntry
from schemas import JournalEntryCreate, JournalEntryResponse
app = FastAPI(title="MoodTracker Journal API")
sentiment_analyzer = pipeline("sentiment-analysis")
@app.post("/entries", response_model=JournalEntryResponse)
def create_entry(entry: JournalEntryCreate, db: Session = Depends(get_db)):
    try:
        result = sentiment_analyzer(entry.text)[0]
        emotions = [{
            "label": result["label"],
            "confidence": round(result["score"], 4)
        }]
        
        # 2. Save to DB using injected session
        db_entry = JournalEntry(text=entry.text, emotions=emotions)
        db.add(db_entry)
        db.commit()
        db.refresh(db_entry)
        
        return db_entry
    except Exception as e:
        db.rollback() 
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/entries", response_model=list[JournalEntryResponse])
def get_entries(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    entries = db.query(JournalEntry).offset(skip).limit(limit).all()
    return entries