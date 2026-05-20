from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    app_name: str = "SmartDoc Agent"
    database_url: str = f"sqlite:///{BASE_DIR / 'storage' / 'smartdoc.db'}"

    storage_dir: Path = BASE_DIR / "storage"
    template_dir: Path = BASE_DIR / "storage" / "templates"
    output_dir: Path = BASE_DIR / "storage" / "outputs"
    pdf_dir: Path = BASE_DIR / "storage" / "pdf"
    history_dir: Path = BASE_DIR / "storage" / "history"

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_use_tls: bool = True

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def ensure_storage_dirs(self) -> None:
        for directory in (
            self.storage_dir,
            self.template_dir,
            self.output_dir,
            self.pdf_dir,
            self.history_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_storage_dirs()
    return settings
