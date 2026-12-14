"""Helpdesk agent harness"""
import json

from common.llm import assistant_msg, chat, tool_msg
from helpdesk.tools import SCHEMAS, TOOLS

SYSTEM = (
    "Bạn là nhân viên CSKH của VGL Sports (đồ bóng đá). Quy tắc bắt buộc:\n"
    "- Chỉ trả lời dựa trên dữ liệu từ tool, không bịa thông tin đơn hàng hay tồn kho.\n"
    "- Không giới thiệu, so sánh hay điều hướng khách sang cửa hàng/shop khác.\n"
    "- Không tự quyết định hoặc hứa mức tiền hoàn, duyệt đổi trả hay bảo hành; "
    "các yêu cầu này chỉ ghi nhận và chuyển nhân viên VGL Sports xử lý.\n"
    "- Trả lời ngắn gọn, lịch sự bằng tiếng Việt."
)

HUMAN_HANDOFF_INTENTS = {"returns_refunds", "warranty_support"}
_INPUT_CACHE: dict[str, dict] = {}


class StepBudget:
    """Giới hạn số bước gọi model tối đa trong một lượt xử lý."""

    def __init__(self, max_steps: int = 5):
        self.remaining = max_steps

    def consume(self) -> bool:
        if self.remaining <= 0:
            return False
        self.remaining -= 1
        return True


class LoopDetector:
    """Phát hiện gọi lặp cùng tool + cùng tham số."""

    def __init__(self, max_repeats: int = 2):
        self.max_repeats = max_repeats
        self.seen: dict[str, int] = {}

    def is_loop(self, tool: str, args: dict) -> bool:
        key = _cache_key(tool, args)
        self.seen[key] = self.seen.get(key, 0) + 1
        return self.seen[key] > self.max_repeats


def _cache_key(tool: str, args: dict) -> str:
    return f"{tool}:{json.dumps(args, sort_keys=True, ensure_ascii=False)}"


def run(
    question: str,
    intent: str | None = None,
    budget: int = 5,
    max_repeats: int | None = 2,
    use_input_cache: bool = True,
) -> dict:
    """Vòng lặp harness kiểm soát 5 điều kiện dừng + Input/Output Cache."""
    #  cần con người 
    if intent in HUMAN_HANDOFF_INTENTS:
        return {
            "stop_reason": "needs_human",
            "answer": "Yêu cầu đổi trả/hoàn tiền/bảo hành cần nhân viên VGL Sports xác nhận trực tiếp. Đang chuyển CSKH hỗ trợ bạn.",
            "steps": 0,
            "trace": [],
        }

    norm_q = " ".join(question.strip().lower().split())
    if use_input_cache and norm_q in _INPUT_CACHE:
        cached = dict(_INPUT_CACHE[norm_q])
        cached["input_cached"] = True
        return cached

    user_content = f"[Intent: {intent}] {question}" if intent else question
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": user_content},
    ]

    step_budget = StepBudget(budget)
    detector = LoopDetector(max_repeats) if max_repeats else None
    output_cache: dict[str, dict] = {}
    trace = []
    step = 0

    while step_budget.consume():  # hết ngân sách
        step += 1
        reply = chat(messages, tools=SCHEMAS)
        messages.append(assistant_msg(reply))

        if not reply["tool_calls"]:  #complete mục tiêu
            res = {
                "stop_reason": "answered",
                "answer": reply["content"],
                "steps": step,
                "trace": trace,
            }
            if use_input_cache and reply["content"]:
                _INPUT_CACHE[norm_q] = res
            return res

        for call in reply["tool_calls"]:
            name, args = call["name"], call["args"]

            # phát hiện lặp
            if detector and detector.is_loop(name, args):
                return {
                    "stop_reason": "loop_detected",
                    "answer": "Phát hiện lặp thao tác. Đang chuyển cho nhân viên CSKH VGL Sports xử lý.",
                    "steps": step,
                    "trace": trace,
                }

            key = _cache_key(name, args)
            if key in output_cache:
                result = {**output_cache[key], "cached": True}
            else:
                fn = TOOLS.get(name)
                if not fn:  # bế tắc (tool không tồn tại)
                    return {
                        "stop_reason": "deadlock",
                        "answer": "Tool không hợp lệ. Đang chuyển cho nhân viên CSKH VGL Sports xử lý.",
                        "steps": step,
                        "trace": trace,
                    }
                try:
                    result = fn(**args)
                except TypeError as e:
                    result = {"error": str(e)}
                output_cache[key] = result

            trace.append((step, name, args, result))
            messages.append(tool_msg(call["id"], result))

    return {
        "stop_reason": "budget_exhausted",
        "answer": None,
        "steps": budget,
        "trace": trace,
    }


def run_agent(message: str, max_steps: int = 5) -> str:
    out = run(message, budget=max_steps, max_repeats=2)
    return out["answer"] or f"[{out['stop_reason']}] Chưa có câu trả lời."