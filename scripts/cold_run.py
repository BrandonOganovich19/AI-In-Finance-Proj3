"""Cold run: what a stranger does with the README, from a fresh clone and a fresh virtual environment.

    python scripts\\cold_run.py                     # clones origin's main branch
    python scripts\\cold_run.py --ref <commit>      # a specific commit

Steps, in a new temporary folder (never this working copy):
  1. git clone the GitHub repository and record the commit
  2. py -3.13 -m venv .venv                      (README step 1)
  3. pip install -r requirements.txt             (README step 2)
  4. pytest -q                                   (README "Run the tests")
  5. python -m app.integration                   (visible output; checks the decision values)
  6. streamlit run streamlit_app.py --server.headless true, then GET /_stcore/health (README step 3)
  7. scripts/scan_secrets.py in the clone (working tree and git history)
It stops at the first failure and writes results/cold_run_log.txt in THIS folder, with the UTC
time, platform, Python version, commit, each step's command, result and time, and the first
failure. No API key is used: GENAI_API_KEY is removed from the clone's environment, as for a
stranger. Standard library only.
"""
import argparse
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
LOG = HERE / "results" / "cold_run_log.txt"
EXPECT_VALUES = "low $197.17  base $214.73  high $227.49"


def find_git():
    git = shutil.which("git")
    if git:
        return git
    for p in (Path(os.environ.get("LOCALAPPDATA", "")) / "GitHubDesktop").glob("app-*/resources/app/git/cmd/git.exe"):
        return str(p)
    sys.exit("git not found (install Git or GitHub Desktop).")


def python313():
    py = shutil.which("py")
    if py and subprocess.run([py, "-3.13", "-c", "pass"], capture_output=True).returncode == 0:
        return [py, "-3.13"]
    return [sys.executable]


def main():
    ap = argparse.ArgumentParser()
    git = find_git()
    origin = subprocess.run([git, "-C", str(HERE), "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    ap.add_argument("--repo", default=origin)
    ap.add_argument("--ref", default=None)
    ap.add_argument("--keep", action="store_true", help="keep the temporary clone")
    a = ap.parse_args()

    work = Path(tempfile.mkdtemp(prefix="capstone_cold_run_"))
    clone = work / "repo"
    env = {k: v for k, v in os.environ.items() if k not in ("GENAI_API_KEY", "PYTHONPATH", "VIRTUAL_ENV")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    vpy = clone / ".venv" / "Scripts" / "python.exe" if os.name == "nt" else clone / ".venv" / "bin" / "python"
    started = datetime.now(timezone.utc)
    lines = ["COLD RUN LOG", "=" * 72,
             f"UTC start:  {started.isoformat(timespec='seconds')}",
             f"Platform:   {platform.platform()}",
             f"Repository: {a.repo}  (ref: {a.ref or 'default branch'})",
             f"Clone into: a new temporary folder; no API key in the environment", ""]
    results, first_failure = [], None

    def step(label, cmd, cwd, check=None, timeout=1800):
        nonlocal first_failure
        t0 = time.time()
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env, timeout=timeout)
        out = (p.stdout or "") + (p.stderr or "")
        ok = p.returncode == 0 and (check is None or check(out))
        shown = " ".join(Path(c).name if i == 0 else str(c) for i, c in enumerate(cmd))
        lines.extend([f"[{'PASS' if ok else 'FAIL'}] {label}  ({time.time() - t0:.1f} s, exit {p.returncode})",
                      f"    $ {shown}"])
        tail = [l for l in out.splitlines() if l.strip()][-6:]
        lines.extend("    | " + l for l in tail)
        results.append((label, ok))
        if not ok and first_failure is None:
            first_failure = label
        return ok, out

    ok = step("1. Clone from GitHub", [git, "clone", "--quiet", a.repo, str(clone)], work)[0]
    if ok and a.ref:
        ok = step("1b. Check out the requested commit", [git, "checkout", "--quiet", a.ref], clone)[0]
    if ok:
        commit = subprocess.run([git, "-C", str(clone), "log", "-1", "--format=%H %cI %s"], capture_output=True, text=True).stdout.strip()
        lines.insert(5, f"Commit:     {commit}")
        ok = step("2. Fresh virtual environment (Python 3.13)", python313() + ["-m", "venv", ".venv"], clone)[0]
    if ok:
        ok = step("3. pip install -r requirements.txt", [str(vpy), "-m", "pip", "install", "--disable-pip-version-check",
                                                         "-q", "-r", "requirements.txt"], clone)[0]
    if ok:
        ver = subprocess.run([str(vpy), "--version"], capture_output=True, text=True).stdout.strip()
        lines.insert(4, f"Python:     {ver} (fresh .venv in the clone)")
        ok = step("4. Tests: pytest -q", [str(vpy), "-m", "pytest", "-q"], clone, check=lambda o: " passed" in o and " failed" not in o)[0]
    if ok:
        ok = step("5. Visible output: python -m app.integration", [str(vpy), "-m", "app.integration"], clone,
                  check=lambda o: EXPECT_VALUES in o)[0]
    if ok:
        t0 = time.time()
        port = "8599"
        proc = subprocess.Popen([str(vpy), "-m", "streamlit", "run", "streamlit_app.py", "--server.headless", "true",
                                 "--server.port", port, "--browser.gatherUsageStats", "false"], cwd=clone, env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        healthy = False
        for _ in range(45):
            try:
                with urllib.request.urlopen(f"http://localhost:{port}/_stcore/health", timeout=3) as r:
                    healthy = r.status == 200
                    break
            except OSError:
                time.sleep(2)
        proc.terminate()
        lines.extend([f"[{'PASS' if healthy else 'FAIL'}] 6. App starts: streamlit run streamlit_app.py  ({time.time() - t0:.1f} s)",
                      f"    | GET http://localhost:{port}/_stcore/health -> {'ok' if healthy else 'no answer'}"])
        results.append(("6. App starts", healthy))
        if not healthy and first_failure is None:
            first_failure = "6. App starts"
        ok = healthy
    if ok:
        step("7. Secrets scan in the clone", [str(vpy), "scripts/scan_secrets.py"], clone)

    passed = sum(r for _, r in results)
    lines += ["", "=" * 72, "SUMMARY"] + [f"  {'PASS' if r else 'FAIL'}  {l}" for l, r in results]
    lines += [f"\n{passed}/{len(results)} steps passed",
              f"First failure: {first_failure or 'none'}",
              f"UTC end: {datetime.now(timezone.utc).isoformat(timespec='seconds')}"]
    LOG.parent.mkdir(exist_ok=True)
    LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if not a.keep:
        shutil.rmtree(work, ignore_errors=True)
    sys.exit(0 if first_failure is None else 1)


if __name__ == "__main__":
    main()
