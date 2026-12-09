import datetime as dt
from enum import Enum

from pydantic import BaseModel, EmailStr, Field


class ChunkingStrategy(str, Enum):
    FIXED = "fixed"
    SENTENCE = "sentence"


class IngestionResponse(BaseModel):
    document_id: str
    filename: str
    chunking_strategy: ChunkingStrategy
    chunk_count: int


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


class BookingDetails(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    date: dt.date
    time: dt.time


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    booking: BookingDetails | None = None
