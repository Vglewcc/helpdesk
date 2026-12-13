"""Test mẫu để bạn mở rộng. Chạy: python -m pytest -q (cần pip install pytest)."""
import pytest

from helpdesk.agent import LoopDetector, StepBudget


@pytest.mark.skip(reason="TODO: bỏ skip sau khi làm xong StepBudget")
def test_budget_runs_out():
    b = StepBudget(2)
    assert b.consume() and b.consume()
    assert not b.consume()


@pytest.mark.skip(reason="TODO: bỏ skip sau khi làm xong LoopDetector")
def test_loop_detected():
    d = LoopDetector(max_repeats=2)
    assert not d.is_loop("lookup_order", {"order_id": "HV1001"})
    assert not d.is_loop("lookup_order", {"order_id": "HV1001"})
    assert d.is_loop("lookup_order", {"order_id": "HV1001"})
