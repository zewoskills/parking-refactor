"""Install the Quality Gate as .git/hooks/pre-commit."""

import shutil
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "scripts" / "pre-commit"
TARGET = ROOT / ".git" / "hooks" / "pre-commit"


def install() -> int:
    if not (ROOT / ".git").is_dir():
        print("Error: .git folder not found. Run this script inside the repository.")
        return 1
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    TARGET.chmod(TARGET.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    print(f"Quality Gate installed: {TARGET}")
    return 0


if __name__ == "__main__":
    sys.exit(install())
