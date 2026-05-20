from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

from app.services.email_service import EmailService


router = APIRouter(prefix="/email", tags=["email"])


class EmailPayload(BaseModel):
    to_email: EmailStr
    subject: str
    body: str
    attachment_path: str
    confirmed: bool = False


@router.post("/preview")
def preview_email(payload: EmailPayload) -> dict[str, object]:
    try:
        preview = EmailService().preview_email(
            payload.to_email,
            payload.subject,
            payload.body,
            payload.attachment_path,
        )
        return preview.__dict__
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/send")
def send_email(payload: EmailPayload) -> dict[str, str]:
    try:
        EmailService().send_email(
            payload.to_email,
            payload.subject,
            payload.body,
            payload.attachment_path,
            confirmed=payload.confirmed,
        )
        return {"status": "sent"}
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
