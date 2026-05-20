from pathlib import Path

import pytest
from docx import Document

from app.services.docx_service import DocxService


def test_create_document_replaces_placeholders_without_overwriting_template(tmp_path: Path) -> None:
    template_path = tmp_path / "template.docx"
    document = Document()
    document.add_paragraph("Tên: {{TEN_VAN_BAN}}")
    document.add_paragraph("Địa điểm: {{DIA_DIEM}}")
    document.save(template_path)

    service = DocxService(output_dir=tmp_path / "outputs")
    output_path = service.create_document(
        template_path,
        {
            "TEN_VAN_BAN": "Kế hoạch tháng 5",
            "THOI_GIAN": "08:00",
            "DIA_DIEM": "Hà Nội",
            "DON_VI": "Phòng Hành chính",
            "NOI_DUNG": "Nội dung kiểm thử",
            "NGAY_THANG": "18/05/2026",
        },
    )

    assert output_path.exists()
    assert output_path != template_path
    original_text = "\n".join(p.text for p in Document(template_path).paragraphs)
    output_text = "\n".join(p.text for p in Document(output_path).paragraphs)
    assert "{{TEN_VAN_BAN}}" in original_text
    assert "Kế hoạch tháng 5" in output_text
    assert "Hà Nội" in output_text


def test_create_document_raises_when_missing_required_placeholder(tmp_path: Path) -> None:
    template_path = tmp_path / "template.docx"
    document = Document()
    document.add_paragraph("Tên: {{TEN_VAN_BAN}}")
    document.save(template_path)

    service = DocxService(output_dir=tmp_path / "outputs")
    with pytest.raises(ValueError, match="Thiếu placeholder"):
        service.create_document(template_path, {"TEN_VAN_BAN": "Test"})
