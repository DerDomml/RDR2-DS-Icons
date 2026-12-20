#!/usr/bin/env python3
"""Ensure a stale exported YTD cannot hide a failed OpenRAGE extract."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

import build_symbols
from ytd_icons import write_synthetic_ytd


def payload(fill: int) -> bytes:
    return bytes([fill]) * 4096


def write_icon_ytd(path: Path, fill: int) -> None:
    write_synthetic_ytd(
        path,
        [
            ("button_30_img", payload(fill), 64, 64, 77),
            ("ps4_button_30_img", payload(fill + 1), 64, 64, 77),
        ],
    )


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "export"
        dest.mkdir()
        stale = dest / "gamepad_icons_pc.ytd"
        write_icon_ytd(stale, 0x11)
        stale_bytes = stale.read_bytes()

        def fail_extract(openrage, args):
            return subprocess.CompletedProcess(args, 1, "", "extract failed")

        with patch.object(build_symbols, "run_openrage", side_effect=fail_extract):
            try:
                build_symbols.extract_with_openrage(Path("openrage.exe"), Path("game"), dest)
            except SystemExit as exc:
                assert "extract failed" in str(exc)
            else:
                raise AssertionError("failed extract should not succeed")
        assert stale.read_bytes() == stale_bytes

        def ok_extract(openrage, args):
            out_dir = Path(args[args.index("-o") + 1])
            write_icon_ytd(out_dir / "nested" / "gamepad_icons_pc.ytd", 0x22)
            return subprocess.CompletedProcess(args, 0, "ok", "")

        with patch.object(build_symbols, "run_openrage", side_effect=ok_extract):
            extracted = build_symbols.extract_with_openrage(Path("openrage.exe"), Path("game"), dest)
        assert extracted == dest / "gamepad_icons_pc.ytd"
        assert extracted.read_bytes() != stale_bytes
        print("extract stale-file self-test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
