"""Tests for tools (without live DB — testing structure)."""
from src.tools.schemas import TOOL_SCHEMAS


def test_all_tools_have_required_fields():
    for tool in TOOL_SCHEMAS:
        assert "name" in tool
        assert "description" in tool
        assert "input_schema" in tool


def test_refund_tool_has_confirmation():
    refund = next(t for t in TOOL_SCHEMAS if t["name"] == "process_refund")
    assert "customer_confirmed" in refund["input_schema"]["properties"]


def test_escalate_tool_exists():
    names = [t["name"] for t in TOOL_SCHEMAS]
    assert "escalate_to_human" in names
