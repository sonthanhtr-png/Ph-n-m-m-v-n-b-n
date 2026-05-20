from pathlib import Path

import pytest
from docx import Document
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.document_model import GeneratedDocument
from app.models.job_model import Job
from app.models.template_model import Template, TemplateType
from app.services.template_service import TemplateService


@pytest.fixture()
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()


def test_create_template_copies_file_and_saves_metadata(tmp_path: Path, db_session) -> None:
    source = tmp_path / "source.docx"
    document = Document()
    document.add_paragraph("Hello")
    document.save(source)

    service = TemplateService(db_session, template_dir=tmp_path / "templates")
    template = service.create_template(
        source,
        name="Mẫu kế hoạch",
        template_type=TemplateType.KE_HOACH,
        description="Mẫu test",
    )

    assert template.id is not None
    assert template.name == "Mẫu kế hoạch"
    assert Path(template.file_path).exists()
    assert Path(template.file_path) != source
    assert len(service.list_templates()) == 1


def test_create_template_rejects_invalid_extension(tmp_path: Path, db_session) -> None:
    source = tmp_path / "source.txt"
    source.write_text("invalid", encoding="utf-8")

    service = TemplateService(db_session, template_dir=tmp_path / "templates")
    with pytest.raises(ValueError, match="Chỉ hỗ trợ"):
        service.create_template(source, "Sai định dạng", TemplateType.KHAC)
