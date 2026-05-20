import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.template_model import TemplateType
from app.services.template_service import TemplateService


router = APIRouter(prefix="/templates", tags=["templates"])


class TemplateResponse(BaseModel):
    id: int
    name: str
    template_type: str
    file_type: str
    description: str
    file_path: str
    is_active: bool

    model_config = {"from_attributes": True}


@router.post("", response_model=TemplateResponse)
async def upload_template(
    name: str = Form(...),
    template_type: TemplateType = Form(...),
    description: str = Form(""),
    is_active: bool = Form(True),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> TemplateResponse:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".docx", ".xlsx"}:
        raise HTTPException(status_code=400, detail="Chỉ hỗ trợ .docx hoặc .xlsx")

    tmp_path: Path | None = None
    try:
        with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = Path(tmp.name)
        template = TemplateService(db).create_template(
            source_file=tmp_path,
            name=name,
            template_type=template_type,
            description=description,
            is_active=is_active,
        )
        return TemplateResponse.model_validate(template)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        if tmp_path and tmp_path.exists():
            tmp_path.unlink()


@router.get("", response_model=list[TemplateResponse])
def list_templates(
    template_type: TemplateType | None = None,
    active_only: bool = True,
    db: Session = Depends(get_db),
) -> list[TemplateResponse]:
    templates = TemplateService(db).list_templates(template_type, active_only)
    return [TemplateResponse.model_validate(template) for template in templates]


@router.patch("/{template_id}/active", response_model=TemplateResponse)
def set_template_active(
    template_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
) -> TemplateResponse:
    try:
        template = TemplateService(db).set_active(template_id, is_active)
        return TemplateResponse.model_validate(template)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
