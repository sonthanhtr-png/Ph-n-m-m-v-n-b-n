from pathlib import Path

from docx import Document

from app.config import get_settings
from app.utils.file_utils import timestamped_output_name
from app.utils.validation_utils import require_existing_file


DEFAULT_DOCX_PLACEHOLDERS = {
    "TEN_VAN_BAN",
    "THOI_GIAN",
    "DIA_DIEM",
    "DON_VI",
    "NOI_DUNG",
    "NGAY_THANG",
}


class DocxService:
    def __init__(self, output_dir: Path | None = None) -> None:
        self.output_dir = output_dir or get_settings().output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def create_document(
        self,
        template_path: str | Path,
        placeholders: dict[str, str],
        required_placeholders: set[str] | None = None,
    ) -> Path:
        source = require_existing_file(template_path)
        if source.suffix.lower() != ".docx":
            raise ValueError("File mẫu Word phải có định dạng .docx")

        required = required_placeholders or DEFAULT_DOCX_PLACEHOLDERS
        missing_values = [key for key in required if key not in placeholders]
        if missing_values:
            raise ValueError(f"Thiếu placeholder: {', '.join(sorted(missing_values))}")

        document = Document(str(source))
        for paragraph in document.paragraphs:
            self._replace_in_paragraph(paragraph, placeholders)

        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        self._replace_in_paragraph(paragraph, placeholders)

        output_path = self.output_dir / timestamped_output_name(source)
        document.save(output_path)
        return output_path

    @staticmethod
    def _replace_in_paragraph(paragraph, placeholders: dict[str, str]) -> None:
        full_text = paragraph.text
        new_text = full_text
        for key, value in placeholders.items():
            new_text = new_text.replace(f"{{{{{key}}}}}", str(value))
            new_text = new_text.replace(f"{{{{ {key} }}}}", str(value))

        if new_text == full_text:
            return

        if paragraph.runs:
            paragraph.runs[0].text = new_text
            for run in paragraph.runs[1:]:
                run.text = ""
        else:
            paragraph.add_run(new_text)
