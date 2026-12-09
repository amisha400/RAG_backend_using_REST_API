from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pypdf.errors import PyPdfError
from sqlalchemy.orm import Session

from app.database import Document, get_db
from app.schemas import ChunkingStrategy, IngestionResponse
from app.services import chunking, embeddings, extraction, vector_store

router = APIRouter(prefix="/documents", tags=["Document Ingestion"])


@router.post("", response_model=IngestionResponse, status_code=201)
def ingest_document(
    file: Annotated[UploadFile, File()],
    db: Annotated[Session, Depends(get_db)],
    chunking_strategy: Annotated[ChunkingStrategy, Form()] = ChunkingStrategy.FIXED,
) -> IngestionResponse:
    filename = file.filename or ""
    try:
        text = extraction.extract_text(filename, file.file.read())
    except (ValueError, PyPdfError) as error:
        raise HTTPException(400, f"Could not read file: {error}") from error

    chunks = chunking.chunk_text(text, chunking_strategy)
    if not chunks:
        raise HTTPException(400, "No text found in the file.")

    document_id = str(uuid4())
    vector_store.store_chunks(document_id, chunks, embeddings.embed_texts(chunks))

    db.add(
        Document(
            id=document_id,
            filename=filename,
            chunking_strategy=chunking_strategy.value,
            chunk_count=len(chunks),
        )
    )
    db.commit()

    return IngestionResponse(
        document_id=document_id,
        filename=filename,
        chunking_strategy=chunking_strategy,
        chunk_count=len(chunks),
    )
