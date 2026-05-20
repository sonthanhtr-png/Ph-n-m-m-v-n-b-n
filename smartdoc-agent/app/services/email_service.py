import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from pathlib import Path

from app.config import Settings, get_settings
from app.utils.validation_utils import require_existing_file


@dataclass
class EmailPreview:
    to_email: str
    subject: str
    body: str
    attachment_path: str
    ready: bool


class EmailService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def preview_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        attachment_path: str | Path,
    ) -> EmailPreview:
        file_path = require_existing_file(attachment_path)
        return EmailPreview(
            to_email=to_email,
            subject=subject,
            body=body,
            attachment_path=str(file_path),
            ready=bool(to_email and subject),
        )

    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        attachment_path: str | Path,
        confirmed: bool = False,
    ) -> None:
        if not confirmed:
            raise PermissionError("Email chưa được xác nhận gửi")
        preview = self.preview_email(to_email, subject, body, attachment_path)
        if not preview.ready:
            raise ValueError("Thiếu email người nhận hoặc tiêu đề")
        if not self.settings.smtp_host or not self.settings.smtp_from_email:
            raise ValueError("Chưa cấu hình SMTP trong .env")

        message = EmailMessage()
        message["From"] = self.settings.smtp_from_email
        message["To"] = to_email
        message["Subject"] = subject
        message.set_content(body)

        attachment = Path(preview.attachment_path)
        message.add_attachment(
            attachment.read_bytes(),
            maintype="application",
            subtype="octet-stream",
            filename=attachment.name,
        )

        with smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port) as smtp:
            if self.settings.smtp_use_tls:
                smtp.starttls()
            if self.settings.smtp_username:
                smtp.login(self.settings.smtp_username, self.settings.smtp_password)
            smtp.send_message(message)
