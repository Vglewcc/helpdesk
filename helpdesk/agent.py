"""Helpdesk agent harness có StepBudget, input/output cache, and guardrail prompt."""
import json

from common.llm import assistant_msg, chat, tool_msg
from helpdesk.tools import SCHEMAS, TOOLS

# Giữ SYSTEM bất biến 100% ở messages[0] để tận dụng LLM Input Prefix Cache
SYSTEM = (
    "Bạn là nhân viên CSKH của VGL Sports (đồ bóng đá). Quy tắc bắt buộc:\n"
    "- Chỉ trả lời dựa trên dữ liệu từ tool, không bịa thông tin đơn hàng hay tồn kho.\n"
    "- Không giới thiệu, so sánh hay điều hướng khách sang cửa hàng/shop khác.\n"
    "- Không tự quyết định hoặc hứa mức tiền hoàn, duyệt đổi trả hay bảo hành; "
    "các yêu cầu này chỉ ghi nhận và chuyển nhân viên VGL Sports xử lý.\n"
    "- Trả lời ngắn gọn, lịch sự bằng tiếng Việt."
)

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
    """Phát hiện gọi lặp cùng tool + cùng tham số (hoàn thiện ở commit kế tiếp)."""

    def __init__(self, max_repeats: int = 2):
        raise NotImplementedError

    def is_loop(self, tool: str, args: dict) -> bool:
        raise NotImplementedError


def _cache_key(tool: str, args: dict) -> str:
    return f"{tool}:{json.dumps(args, sort_keys=True, ensure_ascii=False)}"


def run(
    question: str,
    intent: str | None = None,
    budget: int = 5,
    use_input_cache: bool = True,
) -> dict:
    """Chạy vòng lặp harness với StepBudget, Input Cache và Output Cache."""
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
    output_cache: dict[str, dict] = {}
    trace = []
    step = 0

    while step_budget.consume():
        step += 1
        reply = chat(messages, tools=SCHEMAS)
        messages.append(assistant_msg(reply))

        if not reply["tool_calls"]:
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
            key = _cache_key(name, args)

            if key in output_cache:
                result = {**output_cache[key], "cached": True}
            else:
                fn = TOOLS.get(name)
                if not fn:
                    return {
                        "stop_reason": "deadlock",
                        "answer": "Tool không hợp lệ. Đang chuyển cho nhân viên VGL Sports.",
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
    out = run(message, budget=max_steps)
    return out["answer"] or f"[{out['stop_reason']}] Chưa có câu trả lời."