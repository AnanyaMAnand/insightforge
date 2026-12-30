from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.auth import User
from app.models.dataset import Dataset
from app.models.document import Document, DocumentChunk
from app.services.auth_service import get_current_user, get_owned_dataset
from app.services.rag_service import RagService, extract_document_text, semantic_chunks
from app.config import settings
from starlette.concurrency import run_in_threadpool

router = APIRouter(prefix="/datasets/{dataset_id}/documents", tags=["Documents"])


@router.post("")
async def upload_document(
    dataset_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    dataset = get_owned_dataset(db, dataset_id, user)

    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf", ".txt", ".md", ".csv", ".tsv"}:
        raise HTTPException(status_code=400, detail="Supported document formats are PDF, TXT, MD, CSV, and TSV.")
    content = await file.read(settings.max_upload_size + 1)
    if len(content) > settings.max_upload_size:
        raise HTTPException(status_code=413, detail="The document exceeds the configured size limit.")

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    path = upload_dir / f"{uuid4().hex}{suffix}"
    await run_in_threadpool(path.write_bytes, content)

    try:
        text = await run_in_threadpool(extract_document_text, path)
        chunks = await run_in_threadpool(semantic_chunks, text)
    except ValueError as exc:
        path.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=f"Document could not be indexed. Reason: {exc}")
    except Exception as exc:
        path.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=f"Document parser failed. Reason: {exc}")
    if not chunks:
        path.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail="The document contains no extractable text.")

    document = Document(
        dataset_id=dataset_id,
        owner_id=user.id if user else None,
        filename=file.filename or f"document{suffix}",
        stored_path=str(path),
        chunk_count=len(chunks),
    )
    db.add(document)
    db.flush()
    for index, chunk in enumerate(chunks):
        db.add(DocumentChunk(document_id=document.id, dataset_id=dataset_id, chunk_index=index, text=chunk))
    db.commit()
    db.refresh(document)
    return {
        "id": document.id,
        "filename": document.filename,
        "chunk_count": document.chunk_count,
        "status": document.status,
    }


@router.get("")
def list_documents(
    dataset_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    get_owned_dataset(db, dataset_id, user)
    query = select(Document).where(Document.dataset_id == dataset_id)
    query = query.where(Document.owner_id == user.id)
    documents = db.scalars(query.order_by(Document.created_at.desc())).all()
    return {
        "documents": [
            {
                "id": document.id,
                "filename": document.filename,
                "status": document.status,
                "chunk_count": document.chunk_count,
                "created_at": document.created_at,
            }
            for document in documents
        ]
    }


@router.get("/search")
def search_documents(
    dataset_id: str,
    q: str,
    limit: int = 5,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not q.strip():
        raise HTTPException(status_code=422, detail="A search query is required.")
    get_owned_dataset(db, dataset_id, user)
    results = RagService().retrieve(db, dataset_id, q, min(max(limit, 1), 20), owner_id=user.id)
    return {"query": q, "results": results}
