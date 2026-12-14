"""Run sample VGL Sports customer queries"""
from pathlib import Path

from helpdesk.agent import run
from helpdesk.schemas import classify_intent

QUESTIONS = [
    "Đơn GZ1001 của tôi tới đâu rồi? SĐT 0901234567.",
    "Giày Nike Mercurial Vapor 17 Academy TF size 42 còn hàng không? Đá sân cỏ nhân tạo được không?",
    "Kiểm tra giúp tôi đơn GZ9999 đang ở đâu.",
]


def main() -> None:
    lines = ["mode: real", ""]
    for i, q in enumerate(QUESTIONS, 1):
        parsed = classify_intent(q)
        out = run(q, intent=parsed.intent.value, budget=5, max_repeats=2, use_input_cache=True)
        lines += [
            f"=== Câu {i}: {q}",
            f"phân loại : {parsed.model_dump(mode='json')}",
        ]
        lines += [f"  bước {s}: {n}({a}) -> {r}" for s, n, a, r in out["trace"]]
        lines += [
            f"kết thúc  : {out['stop_reason']} sau {out['steps']} bước",
            f"trả lời   : {out['answer']}",
            "",
        ]
    text = "\n".join(lines)
    print(text)
    Path("runs").mkdir(exist_ok=True)
    Path("runs/buoi1.txt").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()