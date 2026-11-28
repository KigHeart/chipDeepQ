import json
from pathlib import Path

import pytest

from chipdeepq.snapshot import audit_snapshot


SNAPSHOT = Path("configs/tds001_rev1_snapshot.json")


def test_snapshot_delay_and_budget_audit():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    result = audit_snapshot(data)
    derived = result["derived"]

    assert derived["delay1NsMm_recomputed"] == pytest.approx(140.34, abs=0.02)
    assert derived["listedOpticalLossDb_recomputed"] == pytest.approx(7.0)
    assert derived["unaccountedOpticalLossDb"] == pytest.approx(0.159)
    assert derived["etaPath_from_reported_loss"] == pytest.approx(0.1924, abs=1e-4)
    assert derived["endToEndPdet_from_reported_budget"] == pytest.approx(0.0173, abs=5e-5)


def test_snapshot_flags_detector_efficiency_conflict():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    result = audit_snapshot(data)
    assert any("detector efficiency" in item for item in result["discrepancies"])


def test_snapshot_does_not_claim_qec_reproduction():
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    result = audit_snapshot(data)
    assert result["status"] == "snapshot audit; no device or QEC simulation rerun"
    assert any("QEC acceptance" in item for item in result["not_reproduced"])
