from fastapi import APIRouter

from app.schemas.info import InfoResponse

router = APIRouter(tags=["info"])


@router.get("/info", response_model=InfoResponse)
def get_example():
    return InfoResponse(
        project="CV-RAG-001",
        name="AI Professional Assistant",
        description="RAG assistant for professional profile",
        version="0.1.0",
        rag_enabled=False,
        supported_languages=["es", "en"],
    )
