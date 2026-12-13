"""Yêu cầu 2 — Schema Pydantic phân loại ý định (tính năng 1)."""
from enum import Enum
from typing import Optional

from pydantic import BaseModel


class Intent(str, Enum):
    # TODO: điền 5 loại yêu cầu bạn đã ghi trong README (vd: ORDER_STATUS = "order_status")
    pass


class IntentClassification(BaseModel):
    # TODO: khai báo 3 trường: intent, order_id, phone
    # Gợi ý: order_id và phone là Optional, thêm validator kiểm tra định dạng
    pass
