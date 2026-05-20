from pathlib import Path
from tempfile import NamedTemporaryFile

import streamlit as st

from app.database import SessionLocal, init_db
from app.models.template_model import TemplateFileType, TemplateType
from app.services.ai_service import AIService
from app.services.docx_service import DEFAULT_DOCX_PLACEHOLDERS, DocxService
from app.services.email_service import EmailService
from app.services.excel_service import ExcelService
from app.services.history_service import HistoryService
from app.services.template_service import TemplateService


st.set_page_config(page_title="SmartDoc Agent", layout="wide")
init_db()

TYPE_LABELS = {
    TemplateType.KE_HOACH: "Kế hoạch",
    TemplateType.BAO_CAO: "Báo cáo",
    TemplateType.TO_TRINH: "Tờ trình",
    TemplateType.BIEN_BAN: "Biên bản",
    TemplateType.QUYET_DINH: "Quyết định",
    TemplateType.BIEU_CHAM_DIEM: "Biểu chấm điểm",
    TemplateType.PHU_LUC_HOP_DONG: "Phụ lục hợp đồng",
    TemplateType.KHAC: "Khác",
}


def get_db_session():
    return SessionLocal()


st.title("SmartDoc Agent")
st.caption("Quản lý mẫu Word/Excel và tạo file hành chính từ mẫu có sẵn.")

tab_upload, tab_generate, tab_email, tab_history = st.tabs(
    ["Kho mẫu", "Tạo file", "Email", "Lịch sử"]
)

with tab_upload:
    st.subheader("Upload file mẫu")
    with st.form("upload_template_form", clear_on_submit=True):
        uploaded_file = st.file_uploader("File mẫu .docx hoặc .xlsx", type=["docx", "xlsx"])
        name = st.text_input("Tên mẫu")
        template_type = st.selectbox(
            "Loại mẫu",
            options=list(TemplateType),
            format_func=lambda value: TYPE_LABELS[value],
        )
        description = st.text_area("Mô tả")
        is_active = st.checkbox("Đang sử dụng", value=True)
        submitted = st.form_submit_button("Lưu mẫu")

    if submitted:
        if not uploaded_file or not name.strip():
            st.error("Vui lòng nhập tên mẫu và chọn file.")
        else:
            suffix = Path(uploaded_file.name).suffix
            with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(uploaded_file.getvalue())
                tmp_path = Path(tmp.name)
            db = get_db_session()
            try:
                template = TemplateService(db).create_template(
                    tmp_path,
                    name=name.strip(),
                    template_type=template_type,
                    description=description,
                    is_active=is_active,
                )
                st.success(f"Đã lưu mẫu #{template.id}: {template.name}")
            except Exception as exc:
                st.error(str(exc))
            finally:
                db.close()
                tmp_path.unlink(missing_ok=True)

    st.subheader("Danh sách mẫu")
    db = get_db_session()
    try:
        templates = TemplateService(db).list_templates(active_only=False)
        if templates:
            st.dataframe(
                [
                    {
                        "ID": item.id,
                        "Tên mẫu": item.name,
                        "Loại": item.template_type.value,
                        "File": item.file_type.value,
                        "Đang dùng": item.is_active,
                        "Đường dẫn": item.file_path,
                    }
                    for item in templates
                ],
                use_container_width=True,
            )
        else:
            st.info("Chưa có mẫu nào.")
    finally:
        db.close()

with tab_generate:
    st.subheader("Tạo file từ mẫu")
    user_request = st.text_area("Yêu cầu tạo file", placeholder="Ví dụ: Tạo báo cáo tổng kết tháng 5...")
    db = get_db_session()
    try:
        templates = TemplateService(db).list_templates()
        suggested = AIService().suggest_template(user_request, templates) if user_request else None
        if suggested:
            st.info(f"Gợi ý mẫu: #{suggested.id} - {suggested.name}")

        if not templates:
            st.warning("Cần upload ít nhất một mẫu trước.")
        else:
            selected = st.selectbox(
                "Chọn mẫu",
                options=templates,
                index=templates.index(suggested) if suggested in templates else 0,
                format_func=lambda item: f"#{item.id} - {item.name} ({item.file_type.value})",
            )

            if selected.file_type == TemplateFileType.DOCX:
                st.markdown("**Dữ liệu placeholder Word**")
                placeholders = {}
                defaults = AIService().generate_document_content(user_request)
                cols = st.columns(2)
                for idx, key in enumerate(sorted(DEFAULT_DOCX_PLACEHOLDERS)):
                    placeholders[key] = cols[idx % 2].text_input(key, value=defaults.get(key, ""))
                if st.button("Tạo file Word"):
                    try:
                        output = DocxService().create_document(selected.file_path, placeholders)
                        history = HistoryService(db).record(selected.id, str(output), user_request)
                        st.session_state["last_output_path"] = str(output)
                        st.success(f"Đã tạo file: {output}")
                        st.download_button(
                            "Tải file",
                            data=Path(output).read_bytes(),
                            file_name=Path(output).name,
                        )
                    except Exception as exc:
                        st.error(str(exc))
            else:
                st.markdown("**Dữ liệu ô Excel**")
                default_sheet = st.text_input("Sheet (để trống dùng sheet đầu tiên)")
                cell_lines = st.text_area(
                    "Danh sách ô",
                    placeholder="A1=Đơn vị ABC\nB2=Tháng 5\nC3=100",
                    height=160,
                )
                if st.button("Tạo file Excel"):
                    try:
                        cells = {}
                        for line in cell_lines.splitlines():
                            if not line.strip():
                                continue
                            if "=" not in line:
                                raise ValueError(f"Dòng không hợp lệ: {line}")
                            cell, value = line.split("=", 1)
                            cells[cell.strip()] = value.strip()
                        output = ExcelService().create_workbook(
                            selected.file_path,
                            cells,
                            default_sheet=default_sheet.strip() or None,
                        )
                        history = HistoryService(db).record(selected.id, str(output), user_request)
                        st.session_state["last_output_path"] = str(output)
                        st.success(f"Đã tạo file: {output}")
                        st.download_button(
                            "Tải file",
                            data=Path(output).read_bytes(),
                            file_name=Path(output).name,
                        )
                    except Exception as exc:
                        st.error(str(exc))
    finally:
        db.close()

with tab_email:
    st.subheader("Gửi file qua email")
    default_attachment = st.session_state.get("last_output_path", "")
    to_email = st.text_input("Email người nhận")
    subject = st.text_input("Tiêu đề", value="Tài liệu từ SmartDoc Agent")
    body = st.text_area("Nội dung email", value="Xin gửi anh/chị file tài liệu đính kèm.")
    attachment_path = st.text_input("File đính kèm", value=default_attachment)

    if st.button("Preview email"):
        try:
            preview = EmailService().preview_email(to_email, subject, body, attachment_path)
            st.session_state["email_preview"] = preview.__dict__
            st.json(preview.__dict__)
        except Exception as exc:
            st.error(str(exc))

    preview = st.session_state.get("email_preview")
    if preview:
        st.warning("Email chỉ được gửi khi bạn xác nhận.")
        if st.button("Xác nhận gửi email"):
            try:
                EmailService().send_email(
                    preview["to_email"],
                    preview["subject"],
                    preview["body"],
                    preview["attachment_path"],
                    confirmed=True,
                )
                st.success("Đã gửi email.")
            except Exception as exc:
                st.error(str(exc))

with tab_history:
    st.subheader("Lịch sử file đã tạo")
    db = get_db_session()
    try:
        items = HistoryService(db).list_history()
        if not items:
            st.info("Chưa có lịch sử tạo file.")
        else:
            st.dataframe(
                [
                    {
                        "ID": item.id,
                        "Template ID": item.template_id,
                        "Output": item.output_path,
                        "Yêu cầu": item.request_text,
                        "Email": item.recipient_email,
                        "Ngày tạo": item.created_at,
                    }
                    for item in items
                ],
                use_container_width=True,
            )
    finally:
        db.close()
