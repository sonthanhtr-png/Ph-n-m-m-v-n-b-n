import shutil
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.template_model import Template, TemplateFileType, TemplateType
from app.utils.file_utils import unique_filename, validate_template_extension
from app.utils.validation_utils import require_existing_file


class TemplateService:
    def __init__(self, db: Session, template_dir: Path | None = None) -> None:
        self.db = db
        self.template_dir = template_dir or get_settings().template_dir
        self.template_dir.mkdir(parents=True, exist_ok=True)

    def create_template(
        self,
        source_file: str | Path,
        name: str,
        template_type: TemplateType,
        description: str = "",
        is_active: bool = True,
    ) -> Template:
        source = require_existing_file(source_file)
        file_type = validate_template_extension(source.name)
        destination = self.template_dir / unique_filename(source.name)
        shutil.copy2(source, destination)

        template = Template(
            name=name,
            template_type=template_type,
            file_type=TemplateFileType(file_type),
            description=description,
            file_path=str(destination),
            is_active=is_active,
        )
        self.db.add(template)
        self.db.commit()
        self.db.refresh(template)
        return template

    def list_templates(
        self,
        template_type: TemplateType | None = None,
        active_only: bool = True,
    ) -> list[Template]:
        statement = select(Template)
        if template_type:
            statement = statement.where(Template.template_type == template_type)
        if active_only:
            statement = statement.where(Template.is_active.is_(True))
        return list(self.db.scalars(statement.order_by(Template.updated_at.desc())).all())

    def get_template(self, template_id: int) -> Template:
        template = self.db.get(Template, template_id)
        if not template:
            raise ValueError(f"Không tìm thấy mẫu ID {template_id}")
        return template

    def set_active(self, template_id: int, is_active: bool) -> Template:
        template = self.get_template(template_id)
        template.is_active = is_active
        self.db.commit()
        self.db.refresh(template)
        return template
