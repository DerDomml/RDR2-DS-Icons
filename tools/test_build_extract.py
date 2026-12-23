#!/usr/bin/env python3
"""Ensure a stale exported YTD cannot hide a failed OpenRAGE extract."""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

import build_symbols
import install_mod
from create_glyph import render_options_rgba
from dds_bc3 import encode_bc3
from ytd_icons import system_button_icons_match, write_synthetic_ytd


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


def test_find_openrage_in_mod_folder() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "openrage-empty").mkdir()
        unrelated = root / "other" / "openrage.exe"
        unrelated.parent.mkdir()
        unrelated.touch()
        executable = root / "OpenRAGE-v0.9.0-windows-x86_64" / "nested" / "openrage.exe"
        executable.parent.mkdir(parents=True)
        executable.touch()
        with patch.object(build_symbols, "ROOT", root), \
                patch.object(build_symbols.shutil, "which", return_value=None):
            assert build_symbols.find_openrage(None) == executable


def test_find_openrage_existing_locations() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        executable = root / "work" / "openrage" / "openrage.exe"
        executable.parent.mkdir(parents=True)
        executable.touch()
        with patch.object(build_symbols, "ROOT", root), \
                patch.object(build_symbols.shutil, "which", return_value=None):
            assert build_symbols.find_openrage(None) == executable
            assert build_symbols.find_openrage(str(executable)) == executable


def test_openrage_keys_skip_when_cached() -> None:
    with patch.object(build_symbols, "keys_ready", return_value=True), \
            patch.object(build_symbols.subprocess, "run") as run:
        build_symbols.ensure_rdr2_keys(Path("openrage.exe"), Path("game"))
    assert not run.called


def test_openrage_keys_setup_is_explicit_and_verified() -> None:
    if os.name != "nt":
        return

    completed = subprocess.CompletedProcess([], 0)
    with patch.object(build_symbols, "keys_ready", side_effect=[False, True]), \
            patch.object(build_symbols.subprocess, "run", return_value=completed) as run:
        build_symbols.ensure_rdr2_keys(Path("openrage.exe"), Path("game"))

    args = run.call_args.args[0]
    assert Path(args[0]).name.lower() == "powershell.exe"
    assert args[1:5] == ["-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]
    assert Path(args[5]).name == "setup_openrage_keys.ps1"
    assert args[6:] == ["-OpenRage", "openrage.exe", "-Game", "game"]

    canceled = subprocess.CompletedProcess([], 2)
    with patch.object(build_symbols, "keys_ready", return_value=False), \
            patch.object(build_symbols.subprocess, "run", return_value=canceled):
        try:
            build_symbols.ensure_rdr2_keys(Path("openrage.exe"), Path("game"))
        except SystemExit as exc:
            assert "canceled" in str(exc)
        else:
            raise AssertionError("a canceled key setup must not continue")


def main() -> int:
    test_find_openrage_in_mod_folder()
    test_find_openrage_existing_locations()
    test_openrage_keys_skip_when_cached()
    test_openrage_keys_setup_is_explicit_and_verified()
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

        source = Path(tmp) / "source.ytd"
        write_synthetic_ytd(
            source,
            [
                ("button_30_img", payload(0x11), 64, 64, 77),
                ("ps4_button_30_img", payload(0x22), 64, 64, 77),
                ("button_38_img", payload(0x33), 64, 64, 77),
                ("ps4_button_38_img", payload(0x44), 64, 64, 77),
                ("button_39_img", payload(0x55), 64, 64, 77),
                ("ps4_button_39_img", payload(0x66), 64, 64, 77),
            ],
        )
        pack_dir = Path(tmp) / "pack"
        pack_dir.mkdir()
        old_pack = pack_dir / build_symbols.ICON_YTD
        old_pack.write_bytes(source.read_bytes())
        with patch.dict(build_symbols.PACK_DIRS, {"ds5": pack_dir}), \
                patch.object(build_symbols, "ensure_source_ytd", return_value=source), \
                patch.object(build_symbols, "WORK", Path(tmp)):
            built = install_mod.ensure_built("ds5", Path(tmp), None, None)
            assert built == old_pack
            options = encode_bc3(64, 64, render_options_rgba(64))
            assert system_button_icons_match(built, options, use_touchpad=True)
        with patch.dict(build_symbols.PACK_DIRS, {"ds5": pack_dir}), \
                patch.object(build_symbols, "ensure_source_ytd", side_effect=SystemExit("no source")):
            assert install_mod.ensure_built("ds5", Path(tmp), None, None) == old_pack
            old_pack.write_bytes(source.read_bytes())
            try:
                install_mod.ensure_built("ds5", Path(tmp), None, None)
            except install_mod.InstallError as exc:
                assert "no source" in str(exc)
                assert "needs rebuilding" in str(exc)
            else:
                raise AssertionError("an outdated cached pack must not be installed")
        print("extract stale-file self-test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
