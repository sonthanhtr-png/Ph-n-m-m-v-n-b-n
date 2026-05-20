from sqlalchemy.orm import Session

from app.models.document_model import GeneratedDocument


class HistoryService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def record(
        self,
        template_id: int,
        output_path: str,
        request_text: str = "",
        recipient_email: str = "",
    ) -> GeneratedDocument:
        item = GeneratedDocument(
            template_id=template_id,
            output_path=output_path,
            request_text=request_text,
            recipient_email=recipient_email,
        )
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def list_history(self, limit: int = 50) -> list[GeneratedDocument]:
        return (
            self.db.query(GeneratedDocument)
            .order_by(GeneratedDocument.created_at.desc())
            .limit(limit)
            .all()
        )
