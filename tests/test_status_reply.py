"""Offline regression for the app's status route."""

import pytest

from app import pipeline


@pytest.mark.parametrize(
    ("reply", "fallback_expected"),
    [
        ("What is the status of my report?", True),
        ("  WHAT IS THE STATUS OF MY REPORT?  ", True),
        ("", True),
        (None, True),
        ("Contact the help desk for an update on your existing report.", False),
    ],
)
def test_status_reply(monkeypatch, reply, fallback_expected):
    question = "What is the status of my report?"
    decision = pipeline.router.Decision(route="status", confidence=1.0, evidence=question)
    monkeypatch.setattr(pipeline, "_recall", lambda *_: [])
    monkeypatch.setattr(pipeline.router, "classify", lambda *_: (decision, {}))
    monkeypatch.setattr(pipeline.router, "respond", lambda *_: (reply, {}))

    trace = pipeline.handle(question, unattended=True, persist=False)

    assert trace.notes["route"] == "status"
    if fallback_expected:
        assert trace.outcome == "degraded"
        assert "cannot check the current status" in trace.output
        assert "4796-2222" in trace.output
        assert "status: unusable reply" in trace.notes["checks_fired"]
    else:
        assert trace.outcome == "ok"
        assert trace.output == reply
        assert "status: unusable reply" not in trace.notes.get("checks_fired", [])
