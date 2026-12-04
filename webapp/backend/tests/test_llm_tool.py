"""Test di tools/llm_tool.call_tool con un client Anthropic finto (nessuna rete)."""
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))

import pytest  # noqa: E402

from llm_tool import call_tool  # noqa: E402

TOOL = {"name": "report_x", "description": "d", "input_schema": {"type": "object", "properties": {}}}


def _resp(blocks, stop="end_turn"):
    return SimpleNamespace(content=blocks, stop_reason=stop)


def _tool_use(name="report_x", data=None):
    return SimpleNamespace(type="tool_use", name=name, input=data or {"ok": 1})


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []
        self.messages = self

    def create(self, **kw):
        self.calls.append(kw)
        return self.responses.pop(0)


def test_non_forza_il_tool():
    c = FakeClient([_resp([_tool_use()], "tool_use")])
    out = call_tool(c, model="claude-opus-5-5", tool=TOOL, system="S",
                    messages=[{"role": "user", "content": "x"}], max_tokens=600)
    assert out == {"ok": 1}
    kw = c.calls[0]
    assert kw["tool_choice"]["type"] == "auto"
    assert "report_x" in kw["system"] and kw["system"].startswith("S")
    assert kw["max_tokens"] >= 8000


def test_secondo_tentativo_se_manca_il_tool():
    text = SimpleNamespace(type="text", text="ecco")
    c = FakeClient([_resp([text]), _resp([_tool_use(data={"a": 2})], "tool_use")])
    out = call_tool(c, model="m", tool=TOOL, messages=[{"role": "user", "content": "x"}])
    assert out == {"a": 2}
    convo = c.calls[1]["messages"]
    assert [m["role"] for m in convo] == ["user", "assistant", "user"]


def test_errore_dopo_due_tentativi():
    c = FakeClient([_resp([]), _resp([])])
    with pytest.raises(RuntimeError, match="report_x"):
        call_tool(c, model="m", tool=TOOL, messages=[{"role": "user", "content": "x"}])
    assert [m["role"] for m in c.calls[1]["messages"]] == ["user", "user"]
