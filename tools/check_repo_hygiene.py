"""Repository hygiene checker enforcing em-dash, git-trailer, YAML, and badge rules."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_NAME = "uat-defect-sla-triage"
EXPECTED_USER = "levi5785"
EM_DASH = "\u2014"
TEXT_EXTS = {
    ".py", ".md", ".sql", ".sh", ".bat", ".yml", ".yaml", ".json", ".toml", ".html", ".svg",
}
FORBIDDEN_NAMES = ("defense", "study", "interview", "cheatsheet", "prep-notes")
FORBIDDEN_GIT = (
    re.compile(r"co-authored-by:", re.IGNORECASE),
    re.compile(r"generated-with:", re.IGNORECASE),
    re.compile(r"\b(claude|chatgpt|gemini|copilot)\b", re.IGNORECASE),
)


def main() -> int:
    errors: list[str] = []
    for path in sorted(ROOT.rglob("*")):
        if ".git" in path.parts or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(ROOT).as_posix()
        for tok in FORBIDDEN_NAMES:
            if tok in path.name.lower():
                errors.append(f"Forbidden study/defense filename: {rel}")
        if not path.is_file():
            continue
        if path.suffix.lower() not in TEXT_EXTS and path.name not in (
            "Makefile", "Dockerfile", "LICENSE",
        ):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if EM_DASH in text and rel != "tools/check_repo_hygiene.py":
            errors.append(f"Em dash found in {rel}")
        if rel == "README.md":
            for ph in ("YOUR_USERNAME", "USERNAME/", "<username>"):
                if ph in text:
                    errors.append(f"Placeholder {ph} in README.md")
            for url in re.findall(r"https://github\.com/[^\s\"'<>)]+", text):
                if "actions/workflows" in url and f"/{EXPECTED_USER}/{REPO_NAME}/" not in url:
                    errors.append(f"Badge URL repo mismatch: {url}")

    wf_dir = ROOT / ".github" / "workflows"
    if wf_dir.is_dir():
        try:
            import yaml  # type: ignore
        except ImportError:
            yaml = None
        for wf in sorted(wf_dir.glob("*.yml")):
            raw = wf.read_text(encoding="utf-8")
            if yaml is not None:
                parsed = yaml.safe_load(raw)
                if not isinstance(parsed, dict) or "jobs" not in parsed:
                    errors.append(f"Invalid workflow YAML: {wf.name}")

    if (ROOT / ".git").is_dir():
        proc = subprocess.run(
            ["git", "log", "--format=%H %an <%ae> %B"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            if EM_DASH in proc.stdout:
                errors.append("Em dash found in git log")
            for pat in FORBIDDEN_GIT:
                if pat.search(proc.stdout):
                    errors.append(f"Forbidden git attribution pattern: {pat.pattern}")

    if errors:
        for err in errors:
            print(f"HYGIENE FAIL: {err}", file=sys.stderr)
        return 1
    print("Hygiene OK: zero em dashes, zero AI trailers, zero forbidden files, valid workflows.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
