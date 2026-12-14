import re
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class Intent(str, Enum):
    product_consultation = "product_consultation"
    order_management = "order_management"
    shipping_delivery = "shipping_delivery"
    returns_refunds = "returns_refunds"
    warranty_support = "warranty_support"
    unknown = "unknown"


class IntentResult(BaseModel):
    intent: Intent
    order_id: Optional[str] = Field(None, description="Mã đơn dạng GZ1234")
    phone: Optional[str] = Field(None, description="SĐT Việt Nam, ví dụ 0901234567")

    @field_validator("order_id")
    @classmethod
    def check_order_id(cls, v):
        if v is None:
            return v
        v = v.strip().upper()
        if not re.fullmatch(r"GZ\d{4}", v):
            raise ValueError("order_id phải có dạng GZ####")
        return v

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v):
        if v is None:
            return v
        v = re.sub(r"[ .\-]", "", v)
        if not re.fullmatch(r"(0|\+84)\d{9}", v):
            raise ValueError("phone không hợp lệ")
        return v


def parse_intent(question: str) -> IntentResult:
    """Phân loại theo luật, chạy offline."""
    q = question.lower()
    oid = re.search(r"gz\d{4}", q)
    phone = re.search(r"(?:\+84|0)\d{9}", question)
    if any(k in q for k in ("bảo hành", "bong keo", "lỗi")):
        intent = Intent.warranty_support
    elif any(k in q for k in ("đổi", "trả", "hoàn tiền")):
        intent = Intent.returns_refunds
    elif any(k in q for k in ("giao", "vận chuyển", "tới đâu")):
        intent = Intent.shipping_delivery
    elif any(k in q for k in ("còn hàng", "size", "tồn kho", "so sánh")):
        intent = Intent.product_consultation
    elif oid:
        intent = Intent.order_management
    else:
        intent = Intent.unknown
    return IntentResult(intent=intent, order_id=oid.group(0) if oid else None,
                        phone=phone.group(0) if phone else None)

IntentClassification = IntentResult


def classify_intent(question: str, use_llm_fallback: bool = True) -> IntentResult:
    """Fast-path regex; gọi LLM json_mode nếu regex chưa nhận diện được intent."""
    parsed = parse_intent(question)
    if parsed.intent != Intent.unknown or not use_llm_fallback:
        return parsed

    from common.llm import chat

    prompt = (
        "Phân loại câu hỏi khách hàng VGL Sports thành JSON với 3 khóa: "
        'intent (một trong: product_consultation, order_management, shipping_delivery, '
        'returns_refunds, warranty_support, unknown), order_id (dạng GZ#### hoặc null), '
        "phone (SĐT Việt Nam hoặc null)."
    )
    try:
        reply = chat(
            [{"role": "system", "content": prompt}, {"role": "user", "content": question}],
            json_mode=True,
        )
        return IntentResult.model_validate_json(reply["content"] or "{}")
    except Exception:
        return parsed