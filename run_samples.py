"""Yêu cầu 5 — Chạy 3 câu hỏi mẫu. Cách dùng: python run_samples.py > runs/buoi1.txt"""
from helpdesk.agent import run_agent

SAMPLES = [
    # TODO: thay bằng 3 câu hỏi mẫu của bạn (nên gồm tra đơn, tồn kho, và 1 câu khác)
    "Đơn HV1001 của mình đang ở đâu rồi?",
    "Phin nhôm 8cm còn hàng không?",
    "Cho mình hỏi giờ làm việc của shop?",
]


def main() -> None:
    for i, q in enumerate(SAMPLES, 1):
        print(f"=== Câu {i} ===")
        print(f"Khách: {q}")
        print(f"Trả lời: {run_agent(q)}")
        print()


if __name__ == "__main__":
    main()
