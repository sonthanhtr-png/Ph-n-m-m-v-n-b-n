# SmartDoc Agent

SmartDoc Agent là MVP quản lý file mẫu Word/Excel và tạo file hành chính mới từ mẫu có sẵn. App gồm backend FastAPI, giao diện Streamlit, SQLite qua SQLAlchemy, service xử lý DOCX/XLSX, AI service giả lập và SMTP email service có bước preview trước khi gửi.

## Tính năng chính

- Upload và quản lý mẫu `.docx`, `.xlsx`.
- Phân loại mẫu: kế hoạch, báo cáo, tờ trình, biên bản, quyết định, biểu chấm điểm, phụ lục hợp đồng, khác.
- Lưu metadata mẫu vào SQLite.
- Không ghi đè file mẫu gốc.
- Tạo file Word bằng placeholder `{{TEN_VAN_BAN}}`, `{{THOI_GIAN}}`, `{{DIA_DIEM}}`, `{{DON_VI}}`, `{{NOI_DUNG}}`, `{{NGAY_THANG}}`.
- Tạo file Excel bằng cách ghi dữ liệu vào ô chỉ định, giữ sheet, định dạng và công thức không bị thay đổi ngoài các ô được ghi.
- Xuất file vào `storage/outputs`.
- Lưu lịch sử tạo file.
- Preview email trước khi gửi, không tự gửi nếu chưa xác nhận.

## Cài đặt

```powershell
cd smartdoc-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Cấu hình môi trường

Tạo file `.env` từ mẫu:

```powershell
Copy-Item .env.example .env
```

Cấu hình SMTP nếu muốn gửi email:

```env
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USERNAME=your_username
SMTP_PASSWORD=your_password
SMTP_FROM_EMAIL=smartdoc@example.com
SMTP_USE_TLS=true
```

Nếu chưa cấu hình SMTP, app vẫn tạo file bình thường nhưng thao tác gửi email sẽ báo thiếu cấu hình.

## Chạy backend FastAPI

```powershell
.\.venv\Scripts\Activate.ps1
python run.py
```

Backend mặc định chạy tại:

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Chạy giao diện Streamlit

Mở terminal khác:

```powershell
cd smartdoc-agent
.\.venv\Scripts\Activate.ps1
streamlit run ui/streamlit_app.py --server.port 8501
```

Giao diện mặc định chạy tại http://localhost:8501.

## Chạy test

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

## Cấu trúc thư mục

```text
smartdoc-agent/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   ├── services/
│   ├── routes/
│   └── utils/
├── ui/
│   └── streamlit_app.py
├── storage/
│   ├── templates/
│   ├── outputs/
│   ├── pdf/
│   └── history/
├── prompts/
├── tests/
├── requirements.txt
├── .env.example
├── README.md
└── run.py
```

## Ghi chú mở rộng

`app/services/ai_service.py` hiện là class giả lập với interface ổn định:

- `analyze_user_request()`
- `suggest_template()`
- `generate_document_content()`
- `review_document()`

Khi tích hợp Claude API hoặc OpenAI API, chỉ cần thay implementation bên trong service này và giữ nguyên contract với routes/UI.
