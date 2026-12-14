"""Read-only helpdesk tools """
import json
from pathlib import Path

from common.llm import tool_schema

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load(filename: str) -> dict:
    return json.loads((DATA_DIR / filename).read_text(encoding="utf-8"))


def lookup_order(order_id: str = "") -> dict:
    """Tra cứu trạng thái đơn hàng theo mã (chỉ đọc)."""
    key = order_id.strip().upper()
    if not key:
        return {"found": False, "error": "missing_order_id"}
    order = _load("orders.json").get(key)
    if not order:
        return {"found": False, "error": "order_not_found", "order_id": key}
    return {"found": True, "order_id": key, **order}


TOOLS = {"lookup_order": lookup_order}
SCHEMAS = [
    tool_schema(
        "lookup_order",
        "Tra trạng thái đơn hàng VGL Sports theo mã, ví dụ GZ1001.",
        {"order_id": {"type": "string"}},
    ),
]