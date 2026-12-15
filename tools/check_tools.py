"""Check the two pinned helper checkouts without executing third-party code."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CHECKS = {
    "tools/charles-video-maker": (
        "LICENSE", "skills/charles-video-maker/SKILL.md",
        "skills/charles-video-maker/scripts/footage/compose.py",
        "skills/charles-video-maker/scripts/still_check.py",
        "skills/charles-video-maker/scripts/factcheck.py",
    ),
    "tools/opencode-lemo-opuscar": (
        "LICENSE", "src/index.js", "command/styles.md",
        "skills/lemo-opuscar/SKILL.md", "agent/film-director.md",
    ),
}


def git(cwd, *args):
    return subprocess.check_output(
        ["git", "-C", str(cwd), *args], text=True, encoding="utf-8"
    ).strip()


def main():
    failed = False
    for path, required in CHECKS.items():
        folder = ROOT / path
        try:
            missing = [name for name in required if not (folder / name).is_file()]
            if missing or not (folder / ".git").exists():
                raise ValueError("missing checkout or entry files. Run git submodule update --init -- " + path)
            expected = git(ROOT, "rev-parse", "HEAD:" + path)
            actual = git(folder, "rev-parse", "HEAD")
            if expected != actual:
                raise ValueError(f"expected {expected}, found {actual}")
            if git(folder, "status", "--porcelain", "--untracked-files=no"):
                raise ValueError("local changes to tracked files")
            print("OK", path, actual)
        except (OSError, subprocess.CalledProcessError, ValueError) as err:
            print("FAIL", path, err, file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())