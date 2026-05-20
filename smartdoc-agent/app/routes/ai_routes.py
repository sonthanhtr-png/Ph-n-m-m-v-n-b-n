from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.ai_service import AIService
from app.services.template_service import TemplateService


router = APIRouter(prefix="/ai", tags=["ai"])


class AIRequest(BaseModel):
    user_request: str


@router.post("/analyze")
def analyze(payload: AIRequest) -> dict[str, str]:
    return AIService().analyze_user_request(payload.user_request)


@router.post("/suggest-template")
def suggest_template(payload: AIRequest, db: Session = Depends(get_db)) -> dict[str, object]:
    templates = TemplateService(db).list_templates()
    template = AIService().suggest_template(payload.user_request, templates)
    if not template:
        return {"template": None}
    return {
        "template": {
            "id": template.id,
            "name": template.name,
            "template_type": template.template_type.value,
            "file_type": template.file_type.value,
            "description": template.description,
        }
    }


@router.post("/generate-content")
def generate_content(payload: AIRequest) -> dict[str, str]:
    return AIService().generate_document_content(payload.user_request)


@router.post("/review")
def review(payload: AIRequest) -> dict[str, object]:
    return AIService().review_document(payload.user_request)
