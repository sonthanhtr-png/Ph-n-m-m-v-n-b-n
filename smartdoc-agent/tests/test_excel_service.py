from pathlib import Path

import pytest
from openpyxl import load_workbook, Workbook

from app.services.excel_service import ExcelService


def test_create_workbook_writes_cells_and_keeps_formula(tmp_path: Path) -> None:
    template_path = tmp_path / "template.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Data"
    sheet["A1"] = "Old"
    sheet["B1"] = "=SUM(1,2)"
    workbook.save(template_path)

    service = ExcelService(output_dir=tmp_path / "outputs")
    output_path = service.create_workbook(template_path, {"A1": "New"}, default_sheet="Data")

    assert output_path.exists()
    assert output_path != template_path
    original = load_workbook(template_path, data_only=False)
    output = load_workbook(output_path, data_only=False)
    assert original["Data"]["A1"].value == "Old"
    assert output["Data"]["A1"].value == "New"
    assert output["Data"]["B1"].value == "=SUM(1,2)"


def test_create_workbook_raises_for_missing_sheet(tmp_path: Path) -> None:
    template_path = tmp_path / "template.xlsx"
    Workbook().save(template_path)

    service = ExcelService(output_dir=tmp_path / "outputs")
    with pytest.raises(ValueError, match="Không tồn tại sheet"):
        service.create_workbook(template_path, {"A1": "Value"}, default_sheet="Missing")
