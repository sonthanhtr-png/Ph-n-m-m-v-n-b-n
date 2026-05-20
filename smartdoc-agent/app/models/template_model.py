from datetime import datetime
from enum import Enum

from sqlalchemy import Boolean, DateTime, Enum as SqlEnum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class TemplateType(str, Enum):
    KE_HOACH = "ke_hoach"
    BAO_CAO = "bao_cao"
    TO_TRINH = "to_trinh"
    BIEN_BAN = "bien_ban"
    QUYET_DINH = "quyet_dinh"
    BIEU_CHAM_DIEM = "bieu_cham_diem"
    PHU_LUC_HOP_DONG = "phu_luc_hop_dong"
    KHAC = "khac"


class TemplateFileType(str, Enum):
    DOCX = "docx"
    XLSX = "xlsx"


class Template(Base):
    __tablename__ = "templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    template_type: Mapped[TemplateType] = mapped_column(SqlEnum(TemplateType), nullable=False)
    file_type: Mapped[TemplateFileType] = mapped_column(SqlEnum(TemplateFileType), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    file_path: Mapped[str] = mapped_column(String(1024), nullable=False, unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
