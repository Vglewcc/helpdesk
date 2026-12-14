
from unittest.mock import patch

from helpdesk.agent import LoopDetector, StepBudget, run
from helpdesk.tools import check_stock, lookup_order


def test_budget_runs_out():
    b = StepBudget(2)
    assert b.consume() and b.consume()
    assert not b.consume()


def test_loop_detected():
    d = LoopDetector(max_repeats=2)
    assert not d.is_loop("lookup_order", {"order_id": "GZ1001"})
    assert not d.is_loop("lookup_order", {"order_id": "GZ1001"})
    assert d.is_loop("lookup_order", {"order_id": "GZ1001"})


def test_tools_read_only():
    assert lookup_order("GZ1001")["found"] is True
    assert lookup_order("GZ9999")["error"] == "order_not_found"
    assert check_stock("Mercurial", "42")["quantity"] == 5
    assert check_stock("Mercurial", "50")["error"] == "size_not_available"


def test_stop_conditions_and_caches():
    # cần quyền người
    assert run("Tôi muốn đổi size giày", intent="returns_refunds")["stop_reason"] == "needs_human"

    # bế tắc
    bad_tool = {"content": None, "tool_calls": [{"id": "c1", "name": "issue_refund", "args": {"amount": 500000}}]}
    with patch("helpdesk.agent.chat", return_value=bad_tool):
        assert run("Hoàn tiền đơn GZ1001", budget=3, use_input_cache=False)["stop_reason"] == "deadlock"

    # loop_detected + Output Cache hit
    loop_reply = {"content": None, "tool_calls": [{"id": "c1", "name": "lookup_order", "args": {"order_id": "GZ9999"}}]}
    with patch("helpdesk.agent.chat", return_value=loop_reply):
        out = run("Kiểm tra đơn GZ9999", budget=6, max_repeats=2, use_input_cache=False)
    assert out["stop_reason"] == "loop_detected"
    assert out["trace"][1][3].get("cached") is True

    # answered + Input Cache hit
    ok_reply = {"content": "Đơn GZ1001 đang giao.", "tool_calls": []}
    with patch("helpdesk.agent.chat", return_value=ok_reply) as mock_chat:
        r1 = run("Đơn GZ1001 sao rồi", use_input_cache=True)
        r2 = run("  đơn gz1001   sao rồi ", use_input_cache=True)
    assert r1["stop_reason"] == "answered"
    assert r2.get("input_cached") is True
    assert mock_chat.call_count == 1