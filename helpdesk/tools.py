"""Read-only helpdesk tools - data for VGL Sports."""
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


def check_stock(product: str = "", size: str = "") -> dict:
    """Tra tồn kho theo tên sản phẩm hoặc SKU và size (chỉ đọc)."""
    q = product.strip().lower()
    if not q:
        return {"found": False, "error": "missing_product"}

    for name, info in _load("inventory.json").items():
        sku = info.get("sku", "").lower()
        if q in name.lower() or q == sku:
            if size:
                s = str(size).strip()
                qty = info["stock"].get(s)
                if qty is None:
                    return {
                        "found": True,
                        "product": name,
                        "error": "size_not_available",
                        "sizes": list(info["stock"]),
                    }
                return {
                    "found": True,
                    "product": name,
                    "sku": info.get("sku"),
                    "size": s,
                    "quantity": qty,
                    "in_stock": qty > 0,
                    "surface": info["surface"],
                    "price": info["price"],
                }
            return {
                "found": True,
                "product": name,
                "sku": info.get("sku"),
                "stock": info["stock"],
                "surface": info["surface"],
                "price": info["price"],
            }
    return {"found": False, "error": "product_not_found", "product": product}


TOOLS = {"lookup_order": lookup_order, "check_stock": check_stock}
SCHEMAS = [
    tool_schema(
        "lookup_order",
        "Tra trạng thái đơn hàng VGL Sports theo mã, ví dụ GZ1001.",
        {"order_id": {"type": "string"}},
    ),
    tool_schema(
        "check_stock",
        "Tra tồn kho giày/đồ bóng đá VGL Sports theo tên sản phẩm (hoặc SKU) và size.",
        {"product": {"type": "string"}, "size": {"type": "string"}},
    ),
]