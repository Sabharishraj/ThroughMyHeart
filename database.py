from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import User , JournalEntry, Base

Base.metadata.create_all(bind=engine)
engine = create_engine(
    "sqlite:///journal.db",
    connect_args={"check_same_thread": False} 
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()