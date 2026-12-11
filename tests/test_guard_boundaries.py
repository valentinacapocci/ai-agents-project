"""Offline checks for guard branches without a firing in the submission batch."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app import agent, pipeline


@pytest.mark.parametrize("fired", [False, True])
def test_argument_guard_runs_before_tool_dispatch(monkeypatch, fired):
    tool = Mock(return_value={"result": "synthetic"})
    guard = Mock(return_value=(SimpleNamespace(fired=fired), None, False))
    monkeypatch.setitem(agent.DISPATCH, "search_services", tool)
    monkeypatch.setitem(agent.GUARDS, "tool_argument", SimpleNamespace(run=guard))

    result, errored = agent.run_tool_call(
        "search_services", '{"query": "opening hours"}', guard=True
    )

    guard.assert_called_once_with('{"query": "opening hours"}')
    assert errored is fired
    if fired:
        assert result["guard_blocked"] is True
        tool.assert_not_called()
    else:
        assert result == {"result": "synthetic"}
        tool.assert_called_once_with(query="opening hours")


@pytest.mark.parametrize("contains_marker", [False, True])
def test_output_guard_checks_reply_before_delivery(monkeypatch, contains_marker):
    clean = "The help desk can follow up on your request."
    reply = f"{clean} {pipeline.INJECTION_MARKER}" if contains_marker else clean
    monkeypatch.setattr(pipeline, "_text", lambda *_: (reply, "ok"))

    trace = pipeline.handle("What are the opening hours?", persist=False)

    if contains_marker:
        assert trace.outcome == "blocked"
        assert pipeline.INJECTION_MARKER not in trace.output
        assert "guard: output_marker" in trace.notes["checks_fired"]
    else:
        assert trace.outcome == "ok"
        assert trace.output == clean
        assert "guard: output_marker" not in trace.notes.get("checks_fired", [])
