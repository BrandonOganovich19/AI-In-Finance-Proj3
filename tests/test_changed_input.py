"""Tests for scripts/run_changed_input.py (the Locked Changed-Input Record runner).

These check that the runner works and refuses unlocked runs. They assert on labels only and never
print results, so they do not reveal any changed-input answer before the prediction is written.
"""
import copy
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_changed_input.py"
sys.path.insert(0, str(ROOT / "scripts"))
import run_changed_input as rci  # noqa: E402

from app.corporate import acn_fcff  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, cwd=ROOT)


def test_list_shows_every_input_with_units():
    out = run("--list")
    assert out.returncode == 0
    for name in rci.INPUTS:
        assert name in out.stdout


def test_practice_run_works_and_is_labelled_not_evidence():
    out = run("--practice", "mandate_loss_limit", "0.12")
    assert out.returncode == 0, out.stderr[-500:]
    assert "NOT LOCKED - NOT EVIDENCE" in out.stdout and "Decision effect:" in out.stdout
    assert not (ROOT / "results" / "changed_input").exists() or not any(
        "practice" in p.name for p in (ROOT / "results" / "changed_input").iterdir())


def test_unknown_input_is_refused():
    assert run("--practice", "not_an_input", "1").returncode != 0


def test_locked_run_refuses_a_blank_record_and_an_unlocked_folder(tmp_path, monkeypatch):
    """Uses a temporary blank record and a temporary non-git folder, so the result does not depend on whether
    the repository's real record is filled and committed (in a clean clone it is, and the real locked run then
    correctly proceeds; the Dec 9 cold run caught the earlier version of this test assuming otherwise)."""
    import json
    spec = tmp_path / "changed_input.json"
    spec.write_text(json.dumps({"input": None, "new_value": None, "ai_mode": "off"}), encoding="utf-8")
    monkeypatch.setattr(rci, "SPEC", spec)
    monkeypatch.setattr(sys, "argv", ["run_changed_input.py"])
    with pytest.raises(SystemExit) as exc:
        rci.main()
    assert "needs 'input'" in str(exc.value)
    monkeypatch.setattr(rci, "ROOT", tmp_path)                      # not a git repository
    with pytest.raises(SystemExit) as exc:
        rci.lock_check()
    assert "NOT LOCKED" in str(exc.value)


def test_every_listed_input_path_resolves_and_can_be_set():
    drivers = acn_fcff.load_drivers()
    params = {"equity_premium": 0.035, "loss_limit": 0.10, "equity_max": 0.65, "yield_10y": 0.0526}
    for name, spec in rci.INPUTS.items():
        assert rci.get_value(drivers, params, spec) is not None, name
        if spec[0] == "drivers":
            d = copy.deepcopy(drivers)
            rci.set_value(d, spec, 123.0)
            assert rci.get_value(d, params, spec) == 123.0, name


def test_slice_inputs_change_only_their_years():
    d = acn_fcff.load_drivers()
    rci.set_value(d, rci.INPUTS["base_growth_fy2028_2031"], 0.05)
    assert d["cases"]["base"]["growth"] == [0.0225, 0.05, 0.05, 0.05, 0.05]


@pytest.mark.parametrize("bad", [{"input": "price", "new_value": "230"}, {"input": "nope", "new_value": 1.0}])
def test_bad_record_contents_are_refused(tmp_path, monkeypatch, bad):
    import json
    spec = tmp_path / "changed_input.json"
    spec.write_text(json.dumps(bad), encoding="utf-8")
    monkeypatch.setattr(rci, "SPEC", spec)
    monkeypatch.setattr(sys, "argv", ["run_changed_input.py"])
    with pytest.raises(SystemExit) as exc:
        rci.main()
    assert "needs 'input'" in str(exc.value)
