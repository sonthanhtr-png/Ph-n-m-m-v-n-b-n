from datetime import datetime
from pathlib import Path
from uuid import uuid4


ALLOWED_TEMPLATE_SUFFIXES = {".docx", ".xlsx"}


def ensure_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def validate_template_extension(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_TEMPLATE_SUFFIXES:
        raise ValueError("Chỉ hỗ trợ file mẫu .docx hoặc .xlsx")
    return suffix.lstrip(".")


def safe_filename(filename: str) -> str:
    stem = Path(filename).stem.strip().replace(" ", "_")
    suffix = Path(filename).suffix.lower()
    normalized = "".join(ch for ch in stem if ch.isalnum() or ch in ("_", "-"))
    if not normalized:
        normalized = "template"
    return f"{normalized}{suffix}"


def unique_filename(filename: str) -> str:
    path = Path(safe_filename(filename))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{path.stem}_{timestamp}_{uuid4().hex[:8]}{path.suffix}"


def timestamped_output_name(template_path: Path) -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{template_path.stem}_generated_{timestamp}_{uuid4().hex[:8]}{template_path.suffix}"
