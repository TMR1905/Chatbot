from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime

# Create database file
engine = create_engine("sqlite:///chatbot.db")

# Base class for our models
Base = declarative_base()

# Create session factory
SessionLocal = sessionmaker(bind=engine)


class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True)
    session_id = Column(String, index=True)
    role = Column(String)  # "user" or "assistant"
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


# Create the tables
Base.metadata.create_all(engine)