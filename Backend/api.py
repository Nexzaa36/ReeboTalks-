
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.services.insight_service import InsightService

router = APIRouter()

# Initialize once and reuse for incoming requests
insight_service = InsightService()


class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
def chat(request: ChatRequest):

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:
        response = insight_service.process_query(
            request.message
        )

        return response

    except Exception as error:
        print("API Error:", error)

        raise HTTPException(
            status_code=500,
            detail="Something went wrong while processing your question."
        )
