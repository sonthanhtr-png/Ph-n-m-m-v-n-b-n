from app.models.template_model import Template
from app.utils.text_utils import normalize_search_text


class AIService:
    """AI giả lập, giữ interface ổn định để sau này thay bằng Claude/OpenAI."""

    def analyze_user_request(self, user_request: str) -> dict[str, str]:
        text = normalize_search_text(user_request)
        detected_type = "khac"
        keywords = {
            "ke_hoach": ["kế hoạch", "ke hoach", "plan"],
            "bao_cao": ["báo cáo", "bao cao", "report"],
            "to_trinh": ["tờ trình", "to trinh"],
            "bien_ban": ["biên bản", "bien ban"],
            "quyet_dinh": ["quyết định", "quyet dinh"],
            "bieu_cham_diem": ["chấm điểm", "cham diem"],
            "phu_luc_hop_dong": ["phụ lục", "phu luc", "hợp đồng", "hop dong"],
        }
        for template_type, values in keywords.items():
            if any(keyword in text for keyword in values):
                detected_type = template_type
                break
        return {"detected_template_type": detected_type, "normalized_request": text}

    def suggest_template(self, user_request: str, templates: list[Template]) -> Template | None:
        analysis = self.analyze_user_request(user_request)
        detected_type = analysis["detected_template_type"]
        for template in templates:
            if template.template_type.value == detected_type:
                return template
        return templates[0] if templates else None

    def generate_document_content(self, user_request: str) -> dict[str, str]:
        return {
            "TEN_VAN_BAN": "Văn bản hành chính",
            "THOI_GIAN": "",
            "DIA_DIEM": "",
            "DON_VI": "",
            "NOI_DUNG": user_request,
            "NGAY_THANG": "",
        }

    def review_document(self, content: str) -> dict[str, object]:
        issues = []
        if not content.strip():
            issues.append("Nội dung trống")
        return {"ok": not issues, "issues": issues}
