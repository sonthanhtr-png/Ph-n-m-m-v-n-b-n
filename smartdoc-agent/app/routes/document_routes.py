from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.template_model import TemplateFileType
from app.services.docx_service import DocxService
from app.services.excel_service import ExcelService
from app.services.history_service import HistoryService
from app.services.template_service import TemplateService


router = APIRouter(prefix="/documents", tags=["documents"])


class GenerateDocumentRequest(BaseModel):
    template_id: int
    request_text: str = ""
    placeholders: dict[str, str] = Field(default_factory=dict)
    excel_cells: dict[str, Any] | dict[str, dict[str, Any]] = Field(default_factory=dict)
    default_sheet: str | None = None


class GenerateDocumentResponse(BaseModel):
    output_path: str
    history_id: int


@router.post("/generate", response_model=GenerateDocumentResponse)
def generate_document(
    payload: GenerateDocumentRequest,
    db: Session = Depends(get_db),
) -> GenerateDocumentResponse:
    try:
        template = TemplateService(db).get_template(payload.template_id)
        if template.file_type == TemplateFileType.DOCX:
            output = DocxService().create_document(template.file_path, payload.placeholders)
        else:
            output = ExcelService().create_workbook(
                template.file_path,
                payload.excel_cells,
                default_sheet=payload.default_sheet,
            )
        history = HistoryService(db).record(
            template_id=template.id,
            output_path=str(output),
            request_text=payload.request_text,
        )
        return GenerateDocumentResponse(output_path=str(output), history_id=history.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/history")
def list_history(limit: int = 50, db: Session = Depends(get_db)) -> list[dict[str, Any]]:
    items = HistoryService(db).list_history(limit)
    return [
        {
            "id": item.id,
            "template_id": item.template_id,
            "output_path": item.output_path,
            "request_text": item.request_text,
            "recipient_email": item.recipient_email,
            "created_at": item.created_at.isoformat(),
        }
        for item in items
    ]
