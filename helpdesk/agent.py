"""Yêu cầu 4 — Vòng lặp agent có ngân sách bước + bộ phát hiện lặp (s1_03, s1_04)."""
from .tools import TOOLS  # noqa: F401


class StepBudget:
    """Giới hạn số bước tối đa (theo s1_03)."""

    def __init__(self, max_steps: int = 5):
        # TODO
        raise NotImplementedError

    def consume(self) -> bool:
        """True nếu còn ngân sách (và trừ 1 bước), False nếu hết."""
        raise NotImplementedError


class LoopDetector:
    """Phát hiện gọi lặp cùng tool + cùng tham số (theo s1_04)."""

    def __init__(self, max_repeats: int = 2):
        # TODO
        raise NotImplementedError

    def is_loop(self, tool: str, args: dict) -> bool:
        raise NotImplementedError


def run_agent(message: str, max_steps: int = 5) -> str:
    """Vòng lặp: phân loại -> chọn tool -> gọi tool -> ... -> trả lời."""
    # TODO:
    #  1. phân loại ý định (dùng IntentClassification)
    #  2. while True: chọn hành động; hết ngân sách -> dừng; phát hiện lặp -> dừng
    #  3. gọi TOOLS[tool](**args), lưu kết quả, quyết định dừng hay tiếp tục
    raise NotImplementedError
