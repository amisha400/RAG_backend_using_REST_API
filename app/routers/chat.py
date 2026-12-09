from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ChatRequest, ChatResponse
from app.services import rag

router = APIRouter(prefix="/chat", tags=["Conversational RAG"])


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest, db: Annotated[Session, Depends(get_db)]) -> ChatResponse:
    return rag.answer_message(db, request.session_id, request.message)
