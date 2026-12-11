"""Offline regression for the invoice route's unattended approval decision."""

import pytest

from app import pipeline


@pytest.mark.parametrize(
    ("amounts", "expected_outcome", "expected_gate"),
    [
        (("125.00", "21.25", "146.25"), "ok", False),
        (("1280.80", "217.74", "1498.54"), "blocked", True),
        (("125.00", "21.25", "147.25"), "blocked", True),
    ],
    ids=["within-range", "above-limit", "inconsistent-total"],
)
def test_unattended_invoice_triage(monkeypatch, amounts, expected_outcome, expected_gate):
    fields = {
        "invoice_number": "INV-001-LU",
        "purchase_order": "PO-2026-0431",
        "currency": "EUR",
        **dict(zip(("net_amount", "vat_amount", "total_amount"), amounts, strict=True)),
    }

    def read_group(image, group, names):
        return pipeline.vision.VisionResult(
            doc=image.stem,
            group=group,
            variant="clean",
            fields={name: fields[name] for name in names},
        )

    monkeypatch.setattr(pipeline.vision, "read_group", read_group)
    trace = pipeline.handle(
        "Process this synthetic invoice.",
        image="synthetic-invoice.png",
        unattended=True,
        persist=False,
    )

    assert trace.outcome == expected_outcome
    assert trace.notes["fields_read"] == fields
    approvals = [step for step in trace.steps if step.name == "graph.request_approval"]
    if expected_gate:
        assert len(approvals) == 1
        assert approvals[0].detail["action"] == "post_invoice"
        assert approvals[0].detail["verdict"] == "timeout"
        assert "Held for a person" in trace.output
        assert "approval: timeout" in trace.notes["checks_fired"]
    else:
        assert not approvals
        assert "Eligible for automatic posting" in trace.output
