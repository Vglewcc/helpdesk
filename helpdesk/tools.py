"""Yêu cầu 3 — 2 Tool đọc trên dữ liệu giả JSON (tính năng 2)."""
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def lookup_order(order_id: str) -> dict:
    """Tra đơn hàng theo mã. Chỉ đọc, không sửa dữ liệu."""
    # TODO: đọc data/orders.json, trả {"found": True, "order": {...}} hoặc {"found": False, "error": "..."}
    raise NotImplementedError


def check_stock(query: str) -> dict:
    """Tra tồn kho theo SKU hoặc tên sản phẩm. Chỉ đọc."""
    # TODO: đọc data/inventory.json, trả danh sách sản phẩm khớp
    raise NotImplementedError


TOOLS = {
    "lookup_order": lookup_order,
    "check_stock": check_stock,
}
