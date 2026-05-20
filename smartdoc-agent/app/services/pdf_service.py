from pathlib import Path


class PDFService:
    def export_to_pdf(self, source_path: str | Path) -> Path:
        raise NotImplementedError(
            "Xuất PDF phụ thuộc LibreOffice/MS Office và sẽ được tích hợp ở phiên bản sau."
        )
