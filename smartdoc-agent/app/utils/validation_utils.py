from pathlib import Path


def require_existing_file(path: str | Path) -> Path:
    file_path = Path(path)
    if not file_path.exists() or not file_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy file: {file_path}")
    return file_path


def require_keys(data: dict[str, object], keys: list[str]) -> None:
    missing = [key for key in keys if key not in data or data[key] in (None, "")]
    if missing:
        raise ValueError(f"Thiếu dữ liệu bắt buộc: {', '.join(missing)}")
