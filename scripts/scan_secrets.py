"""Scan this repository for secrets before a commit or a submission. Prints FILE NAMES ONLY.

Checks:
  1. Working tree: any file containing the value of GENAI_API_KEY (if set), any 'sk-...' token,
     any key/secret/password/token assignment, and any .env file (other than .env.example).
  2. Git history (if this is a git repository): the same patterns in every committed version of
     every file, so a key committed and later deleted is still found.

Run:  .\\.venv\\Scripts\\python.exe scripts\\scan_secrets.py
Exit code 0 = nothing found; 1 = something to fix before committing or submitting.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".venv", "venv", "__pycache__", ".pytest_cache", ".git", ".claude"}
PATTERNS = re.compile(
    r"sk-[A-Za-z0-9]{20,}"
    r"|(api[_-]?key|secret|password|passwd|token)\s*[:=]\s*['\"][^'\"\s]{8,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----", re.I)
GIT_FALLBACK = Path(os.environ.get("LOCALAPPDATA", "")) / "GitHubDesktop"


def find_git():
    git = shutil.which("git")
    if git:
        return git
    for p in GIT_FALLBACK.glob("app-*/resources/app/git/cmd/git.exe"):
        return str(p)
    return None


FAKE_MARKER = "scan-secrets: fake value"   # a test line holding a deliberately fake key carries this comment


def scan_text(text, key):
    if key and key in text:          # the real key is never excused, marker or not
        return True
    return any(PATTERNS.search(line) for line in text.splitlines() if FAKE_MARKER not in line)


def main():
    key = os.environ.get("GENAI_API_KEY", "").strip()
    found = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or set(p.relative_to(ROOT).parts) & SKIP:
            continue
        rel = p.relative_to(ROOT).as_posix()
        if p.name.startswith(".env") and p.name != ".env.example":
            found.append(f"working tree: {rel} (a .env file)")
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if scan_text(text, key):
            found.append(f"working tree: {rel}")

    git = find_git()
    if (ROOT / ".git").exists() and git:
        revs = subprocess.run([git, "-C", str(ROOT), "rev-list", "--all"], capture_output=True, text=True).stdout.split()
        for rev in revs:
            files = subprocess.run([git, "-C", str(ROOT), "ls-tree", "-r", "--name-only", rev],
                                   capture_output=True, text=True).stdout.splitlines()
            for f in files:
                if Path(f).name.startswith(".env") and Path(f).name != ".env.example":
                    found.append(f"git history: {rev[:8]}:{f} (a .env file)")
                    continue
                blob = subprocess.run([git, "-C", str(ROOT), "show", f"{rev}:{f}"], capture_output=True).stdout
                if scan_text(blob.decode("utf-8", errors="ignore"), key):
                    found.append(f"git history: {rev[:8]}:{f}")
        print(f"Git history: {len(revs)} commit(s) scanned.")
    else:
        print("Git history: not a git repository yet (working tree only).")

    print(f"GENAI_API_KEY value checked: {'yes' if key else 'no (not set in this shell)'}")
    if found:
        print("POSSIBLE SECRETS (file names only; open them yourself):")
        for f in sorted(set(found)):
            print("  " + f)
        sys.exit(1)
    print("No secrets found.")


if __name__ == "__main__":
    main()
