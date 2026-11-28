import json
from pathlib import Path

from chipdeepq.snapshot import audit_snapshot


def test_explicit_loss_allowance_closes_accounting_without_claiming_measurement():
    snapshot = json.loads(Path("configs/tds001_rev1_snapshot.json").read_text())
    assumptions = json.loads(Path("configs/engineering_assumptions.json").read_text())
    result = audit_snapshot(snapshot, assumptions)
    reconciliation = result["reconciliation"]
    assert reconciliation["component_sum_db"] == 7.0
    assert reconciliation["unallocated_allowance_db"] == 0.159
    assert reconciliation["accounted_total_db"] == 7.159
    assert "physical source is OPEN" in reconciliation["physical_origin_status"]


def test_detector_efficiencies_are_separate_scenarios():
    snapshot = json.loads(Path("configs/tds001_rev1_snapshot.json").read_text())
    assumptions = json.loads(Path("configs/engineering_assumptions.json").read_text())
    result = audit_snapshot(snapshot, assumptions)
    scenarios = result["detector_scenarios"]
    assert scenarios["endToEndOpticalBudget"]["efficiency"] == 0.18
    assert scenarios["twoQuditNoiseModel"]["efficiency"] == 0.35
    assert "must not be averaged" in scenarios["relationship"]
