from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.agents.single_analyst import SingleDataAnalystAgent
from app.services.excel_service import ExcelService
from app.analytics.cleaning import clean_dataframe
from fastapi.responses import StreamingResponse
from app.services.rag_service import RagService
import asyncio
import json
from app.models.auth import User
from app.services.auth_service import get_optional_user, get_owned_dataset

router = APIRouter()
agent = SingleDataAnalystAgent()
excel_service = ExcelService()


class ChatQueryRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)


@router.post("/datasets/{dataset_id}/chat")
def chat_with_analyst(
    dataset_id: str,
    payload: ChatQueryRequest,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    if not payload.query.strip():
        raise HTTPException(status_code=422, detail="Enter a question about this dataset.")
    dataset = get_owned_dataset(db, dataset_id, user)

    path = Path(dataset.stored_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Dataset file missing on server.")

    raw_df = excel_service.read_dataframe(path)
    cleaned_df, _ = clean_dataframe(raw_df)

    # Execute natural language question resolution using SingleDataAnalystAgent
    result = agent.answer_query(cleaned_df, payload.query)
    citations = RagService().retrieve(
        db, dataset_id, payload.query, limit=5, owner_id=user.id
    )

    return {
        "dataset_id": dataset_id,
        "query": payload.query,
        "result": result,
        "citations": citations,
        "grounding": {
            "supported": bool(citations),
            "citation_count": len(citations),
        },
    }


@router.post("/datasets/{dataset_id}/chat/stream")
def stream_chat(
    dataset_id: str,
    payload: ChatQueryRequest,
    db: Session = Depends(get_db),
    user: User | None = Depends(get_optional_user),
):
    if not payload.query.strip():
        raise HTTPException(status_code=422, detail="Enter a question about this dataset.")
    dataset = get_owned_dataset(db, dataset_id, user)
    path = Path(dataset.stored_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Dataset file missing on server.")

    raw_df = excel_service.read_dataframe(path)
    cleaned_df, _ = clean_dataframe(raw_df)
    result = agent.answer_query(cleaned_df, payload.query)
    citations = RagService().retrieve(
        db, dataset_id, payload.query, limit=5, owner_id=user.id
    )
    answer = result.get("answer", "No result was produced.")

    async def events():
        words = answer.split()
        for index in range(0, len(words), 8):
            chunk = " ".join(words[index:index + 8])
            yield f"data: {json.dumps({'type': 'delta', 'text': chunk + (' ' if index + 8 < len(words) else '')})}\n\n"
            await asyncio.sleep(0.03)
        yield f"data: {json.dumps({'type': 'done', 'result': result, 'citations': citations})}\n\n"

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
