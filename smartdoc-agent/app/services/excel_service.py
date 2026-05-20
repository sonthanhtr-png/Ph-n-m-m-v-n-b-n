from pathlib import Path
from typing import Any

from openpyxl import load_workbook

from app.config import get_settings
from app.utils.file_utils import timestamped_output_name
from app.utils.validation_utils import require_existing_file


class ExcelService:
    def __init__(self, output_dir: Path | None = None) -> None:
        self.output_dir = output_dir or get_settings().output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def create_workbook(
        self,
        template_path: str | Path,
        cell_values: dict[str, Any] | dict[str, dict[str, Any]],
        default_sheet: str | None = None,
    ) -> Path:
        source = require_existing_file(template_path)
        if source.suffix.lower() != ".xlsx":
            raise ValueError("File mẫu Excel phải có định dạng .xlsx")

        workbook = load_workbook(source)
        self._write_values(workbook, cell_values, default_sheet)

        output_path = self.output_dir / timestamped_output_name(source)
        workbook.save(output_path)
        return output_path

    @staticmethod
    def _write_values(workbook, cell_values: dict[str, Any] | dict[str, dict[str, Any]], default_sheet: str | None) -> None:
        if not cell_values:
            raise ValueError("Chưa có dữ liệu ô Excel để ghi")

        nested = all(isinstance(value, dict) for value in cell_values.values())
        if nested:
            for sheet_name, values in cell_values.items():
                if sheet_name not in workbook.sheetnames:
                    raise ValueError(f"Không tồn tại sheet: {sheet_name}")
                sheet = workbook[sheet_name]
                for cell, value in values.items():
                    sheet[cell] = value
            return

        sheet_name = default_sheet or workbook.sheetnames[0]
        if sheet_name not in workbook.sheetnames:
            raise ValueError(f"Không tồn tại sheet: {sheet_name}")
        sheet = workbook[sheet_name]
        for cell, value in cell_values.items():
            sheet[cell] = value
