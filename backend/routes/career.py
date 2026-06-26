from fastapi import APIRouter

from backend.schemas import CareerChatRequest, CareerChatResponse
from backend.services.career_service import build_learning_roadmap, career_chat

router = APIRouter(prefix="/career", tags=["career"])


@router.post("/assistant", response_model=CareerChatResponse)
def assistant(payload: CareerChatRequest) -> dict:
    return career_chat(payload.message, payload.resume_context, payload.role)


@router.get("/roadmap")
def roadmap(role: str = "AI Engineer", gaps: str = "RAG,MLOps,System Design") -> dict:
    gap_list = [gap.strip() for gap in gaps.split(",") if gap.strip()]
    return build_learning_roadmap(role, gap_list)
