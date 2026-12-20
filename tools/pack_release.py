#!/usr/bin/env python3
"""Create a source/release zip that does not bundle loaders or game files."""

from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
ARCHIVE_ROOT = f"RDR2-DS5-Symbols-{VERSION}"

INCLUDE_FILES = (
    "LICENSE",
    "NOTICE",
    "VERSION",
    "README.md",
    "Install-DS5.bat",
    "Install-DS4.bat",
    "Configure.bat",
    "Uninstall.bat",
    "symbols.ini",
)
INCLUDE_DIRS = (
    "tools",
    "assets",
    "docs",
    "lml",
)
SKIP_SUFFIXES = {".ytd", ".gfx", ".rpf", ".dds", ".pyc"}
SKIP_NAMES = {".gitkeep", "__pycache__", "install.xml"}


def should_skip(path: Path) -> bool:
    if path.name in SKIP_NAMES or path.suffix.lower() in SKIP_SUFFIXES:
        return True
    if path.suffix.lower() == ".png" and "work" in path.parts:
        return True
    # Generated LML payloads stay out of the public zip.
    if "data" in path.parts and path.suffix.lower() in {".ytd", ".gfx", ".png"}:
        return True
    return False


def main() -> int:
    DIST.mkdir(parents=True, exist_ok=True)
    zip_path = DIST / f"RDR2-DS5-Symbols-{VERSION}.zip"
    if zip_path.exists():
        zip_path.unlink()

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{ARCHIVE_ROOT}/README.txt", readme)
        for name in INCLUDE_FILES:
            zf.write(ROOT / name, f"{ARCHIVE_ROOT}/{name}")
        for dirname in INCLUDE_DIRS:
            base = ROOT / dirname
            for path in base.rglob("*"):
                if path.is_dir() or should_skip(path):
                    continue
                rel = path.relative_to(ROOT).as_posix()
                zf.write(path, f"{ARCHIVE_ROOT}/{rel}")

    print(zip_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
