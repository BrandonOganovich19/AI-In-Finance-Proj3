"""Run the Locked Changed-Input Record: baseline vs ONE changed input, after the prediction is committed.

    .\\.venv\\Scripts\\python.exe scripts\\run_changed_input.py --list      # inputs, current values, units
    .\\.venv\\Scripts\\python.exe scripts\\run_changed_input.py             # the locked run

The locked run refuses to start unless:
  - records/changed_input.json names one input from --list and a new value;
  - this folder is a git repository and records/changed_input.json and docs/validation-and-ai-use.md
    are committed with no later changes (the prediction is locked);
  - Part 1 of section 5 in docs/validation-and-ai-use.md has no "[WRITE HERE]" left.
It records the commit hash and time, runs both cases with the AI mode in the JSON ('off' by default:
the human-verified drivers), and writes results/changed_input/run_<UTC>.txt and .json.

--practice runs without the git and Part 1 checks, prints to the screen only, and labels the output
NOT LOCKED. It is for checking the script; it is not evidence.

AI use: written with Claude (Anthropic, Claude Code). The input choice and the prediction are
Brandon Oganovich's. Education, not investment advice.
"""
import argparse
import copy
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import checks, integration                       # noqa: E402
from app.ai import guidance                               # noqa: E402
from app.corporate import acn_fcff                        # noqa: E402
from app.investment import acn_sleeve                     # noqa: E402

SPEC = ROOT / "records" / "changed_input.json"
DOC = ROOT / "docs" / "validation-and-ai-use.md"
OUT = ROOT / "results" / "changed_input"

# name -> (where, path, units, description)
INPUTS = {
    "price":                    ("drivers", ["market", "price"], "USD per share", "ACN share price (also moves WACC weights)"),
    "risk_free_rate":           ("drivers", ["capital", "risk_free_rate", "value"], "decimal", "DCF risk-free rate"),
    "equity_risk_premium":      ("drivers", ["capital", "equity_risk_premium", "value"], "decimal", "DCF equity risk premium"),
    "beta":                     ("drivers", ["capital", "beta", "value"], "number", "DCF equity beta"),
    "pre_tax_cost_of_debt":     ("drivers", ["capital", "pre_tax_cost_of_debt", "value"], "decimal", "DCF pre-tax cost of debt"),
    "terminal_growth":          ("drivers", ["capital", "terminal_growth", "value"], "decimal", "DCF terminal growth"),
    "tax_rate":                 ("drivers", ["operating", "tax_rate", "value"], "decimal", "Tax rate, all cases"),
    "capex_ratio":              ("drivers", ["operating", "capex_ratio", "value"], "decimal of revenue", "Capex, all cases"),
    "depreciation_ratio":       ("drivers", ["operating", "depreciation_ratio", "value"], "decimal of opening PP&E", "Depreciation"),
    "fy2027_operating_margin":  ("drivers", ["operating", "fy2027_operating_margin_base", "value"], "decimal", "Base FY2027 operating margin (SG&A calibration)"),
    "base_growth_fy2027":       ("drivers", ["cases", "base", "growth", 0], "decimal", "Base case FY2027 revenue growth"),
    "base_growth_fy2028_2031":  ("drivers", ["cases", "base", "growth", "1:"], "decimal", "Base case FY2028-FY2031 revenue growth (each year)"),
    "low_optimization_cost":    ("drivers", ["cases", "low", "business_optimization", ":"], "USD millions a year", "Low case recurring optimization cost"),
    "mandate_equity_premium":   ("mandate", "equity_premium", "decimal", "Mandate equity premium over the 10-yr yield"),
    "mandate_loss_limit":       ("mandate", "loss_limit", "decimal", "Mandate 1-in-20 bad-year loss limit"),
    "mandate_equity_max":       ("mandate", "equity_max", "decimal", "Mandate stock cap"),
    "mandate_yield_10y":        ("mandate", "yield_10y", "decimal", "Mandate 10-yr yield signal"),
}


def get_value(drivers, params, spec):
    where, path = spec[0], spec[1]
    if where == "mandate":
        return params[path]
    node = drivers
    for key in path[:-1]:
        node = node[key]
    last = path[-1]
    if last == ":":
        return node[0] if len(set(node)) == 1 else node
    if last == "1:":
        rest = node[1:]
        return rest[0] if len(set(rest)) == 1 else rest
    return node[last]


def set_value(drivers, spec, value):
    node = drivers
    for key in spec[1][:-1]:
        node = node[key]
    last = spec[1][-1]
    if last == ":":
        node[:] = [value] * len(node)
    elif last == "1:":
        node[1:] = [value] * (len(node) - 1)
    else:
        node[last] = value


def find_git():
    git = shutil.which("git")
    if git:
        return git
    for p in (Path(os.environ.get("LOCALAPPDATA", "")) / "GitHubDesktop").glob("app-*/resources/app/git/cmd/git.exe"):
        return str(p)
    return None


def git(*args):
    return subprocess.run([find_git(), "-C", str(ROOT), *args], capture_output=True, text=True)


def lock_check():
    """Returns (commit_hash, commit_time, remote) or raises SystemExit with the reason."""
    if not find_git() or not (ROOT / ".git").exists():
        sys.exit("NOT LOCKED: this folder is not a git repository yet. Commit the prediction first.")
    rels = [p.relative_to(ROOT).as_posix() for p in (SPEC, DOC)]
    for rel in rels:
        if not git("ls-files", "--error-unmatch", rel).returncode == 0:
            sys.exit(f"NOT LOCKED: {rel} is not committed.")
    dirty = git("status", "--porcelain", "--", *rels).stdout.strip()
    if dirty:
        sys.exit(f"NOT LOCKED: changes after the prediction commit:\n{dirty}\nCommit or undo them first.")
    part1 = DOC.read_text(encoding="utf-8").split("### Part 1", 1)[-1].split("### Part 2", 1)[0]
    if "[WRITE HERE]" in part1:
        sys.exit("NOT LOCKED: Part 1 of section 5 still has [WRITE HERE]. Write the prediction and commit it.")
    log = git("log", "-1", "--format=%H%x09%cI", "--", *rels).stdout.strip().split("\t")
    remote = git("remote", "get-url", "origin").stdout.strip() or "(no remote)"
    unpushed = git("log", "--oneline", "@{u}..HEAD").stdout.strip() if remote != "(no remote)" else ""
    if unpushed:
        print("WARNING: the prediction commit is not pushed to GitHub yet. Push it so the time is public.")
    return log[0], log[1], remote


def summarize(res, params):
    v, rows = res["valuation"], res["decision"]["rows"]
    out = {f"value_{r['case']}": r["value_per_share"] for r in rows}
    out.update({f"acn_return_{r['case']}": r["acn_expected_return"] for r in rows})
    out.update({f"weight_{r['case']}": r["acn_weight"] for r in rows})
    out.update({f"entry_{r['case']}": r["entry_price"] for r in rows})
    out.update({f"portfolio_return_{r['case']}": r["portfolio_return"] for r in rows})
    out["holds_acn_any_case"] = any((r["acn_weight"] or 0) > 0 for r in rows)
    out["price"] = v["price"]
    return out


def direction(a, b):
    if a is None or b is None:
        return "n/a" if a == b else "changed (none <-> value)"
    if isinstance(a, bool):
        return "no change" if a == b else f"{a} -> {b}"
    d = b - a
    return "no change" if abs(d) < 1e-9 else ("up" if d > 0 else "down")


def fmt(k, x):
    if x is None:
        return "none"
    if isinstance(x, bool):
        return str(x)
    if k.startswith(("weight", "acn_return", "portfolio_return")):
        return f"{x:.2%}"
    return f"{x:,.2f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="show the inputs that can be changed")
    ap.add_argument("--practice", nargs=2, metavar=("INPUT", "NEW_VALUE"),
                    help="unlocked practice run (screen only, not evidence)")
    a = ap.parse_args()

    human = acn_fcff.load_drivers()
    _, _, _, params = acn_sleeve.load_inputs()
    if a.list:
        print(f"{'input':<26}{'current value':>18}  units / what it is")
        for name, spec in INPUTS.items():
            cur = get_value(human, params, spec)
            print(f"{name:<26}{str(cur):>18}  {spec[2]} - {spec[3]}")
        return

    if a.practice:
        name, new = a.practice[0], float(a.practice[1])
        ai_mode, locked = "off", None
    else:
        spec_json = json.loads(SPEC.read_text(encoding="utf-8"))
        name, new, ai_mode = spec_json.get("input"), spec_json.get("new_value"), spec_json.get("ai_mode", "off")
        if name not in INPUTS or isinstance(new, bool) or not isinstance(new, (int, float)):
            sys.exit("records/changed_input.json needs 'input' (a name from --list) and a numeric 'new_value'.")
        locked = lock_check()
    if name not in INPUTS:
        sys.exit(f"Unknown input '{name}'. See --list.")
    if ai_mode not in ("off", "cached"):
        sys.exit("ai_mode must be 'off' (human-verified drivers) or 'cached' (the saved, guarded AI extraction).")

    base_drivers = guidance.resolve_drivers(ai_mode, human)["drivers"]
    spec = INPUTS[name]
    old = get_value(base_drivers, params, spec)
    changed_drivers, overrides = copy.deepcopy(base_drivers), {}
    if spec[0] == "mandate":
        overrides[spec[1]] = new
    else:
        set_value(changed_drivers, spec, new)

    started = datetime.now(timezone.utc)
    before = integration.run(base_drivers)
    after = integration.run(changed_drivers, mandate_overrides=overrides or None)
    p_after = acn_sleeve.load_inputs(overrides=overrides or None)[3]
    s0, s1 = summarize(before, params), summarize(after, p_after)
    prem0 = checks.equity_premium_consistency(base_drivers, params)["gap"]
    prem1 = checks.equity_premium_consistency(changed_drivers, p_after)["gap"]

    lines = [
        "LOCKED CHANGED-INPUT RECORD: RUN" if locked else "PRACTICE RUN - NOT LOCKED - NOT EVIDENCE",
        "Education only, not investment advice.",
        f"Run (UTC): {started.isoformat(timespec='seconds')}   Python {platform.python_version()}   AI mode: {ai_mode}",
    ]
    if locked:
        lines.append(f"Prediction commit: {locked[0]} at {locked[1]}   remote: {locked[2]}")
    lines += [f"Input: {name} ({spec[3]})", f"Old -> new: {old} -> {new}  [{spec[2]}]", "",
              f"{'output':<24}{'old':>14}{'new':>14}  direction"]
    for k in s0:
        lines.append(f"{k:<24}{fmt(k, s0[k]):>14}{fmt(k, s1[k]):>14}  {direction(s0[k], s1[k])}")
    lines.append(f"{'premium_gap (Ke - mandate)':<24}{prem0:>14.2%}{prem1:>14.2%}  {direction(prem0, prem1)}")
    lines += ["", "Decision effect: " + ("hold/no-hold answer CHANGED" if s0["holds_acn_any_case"] != s1["holds_acn_any_case"]
                                       else "hold/no-hold answer unchanged")]
    text = "\n".join(lines) + "\n"
    print(text)
    if locked:
        OUT.mkdir(parents=True, exist_ok=True)
        stamp = started.strftime("%Y%m%dT%H%M%SZ")
        (OUT / f"run_{stamp}.txt").write_text(text, encoding="utf-8")
        (OUT / f"run_{stamp}.json").write_text(json.dumps(
            {"input": name, "old": old, "new": new, "units": spec[2], "ai_mode": ai_mode,
             "prediction_commit": locked[0], "prediction_commit_time": locked[1], "remote": locked[2],
             "run_utc": started.isoformat(timespec="seconds"), "before": s0, "after": s1,
             "premium_gap_before": prem0, "premium_gap_after": prem1}, indent=2), encoding="utf-8")
        print(f"Saved: results/changed_input/run_{stamp}.txt and .json")


if __name__ == "__main__":
    main()
