#!/usr/bin/env python3
"""Install, switch, backup, and uninstall against a fake RDR2 folder."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import install_mod
from ytd_icons import write_synthetic_ytd


def payload(fill: int) -> bytes:
    return bytes([fill]) * 4096


def make_fake_game(root: Path) -> Path:
    game = root / "Red Dead Redemption 2"
    (game / "lml" / "stream").mkdir(parents=True)
    (game / "RDR2.exe").write_bytes(b"fake")
    (game / "dinput8.dll").write_bytes(b"fake")
    (game / "vfs.asi").write_bytes(b"fake")
    (game / "lml" / "mods.xml").write_text(
        """<?xml version="1.0" encoding="utf-8"?>
<ModsManager>
  <Mods>
    <Mod folder="Other-Mod">
      <Name>Other Mod</Name>
      <Enabled>true</Enabled>
    </Mod>
    <Mod folder="RDR2-DS5-Symbols">
      <Name>RDR2 DualSense Symbols</Name>
      <Enabled>false</Enabled>
    </Mod>
  </Mods>
  <LoadOrder>
    <Mod>Other-Mod</Mod>
    <Mod>RDR2-DS5-Symbols</Mod>
  </LoadOrder>
</ModsManager>
""",
        encoding="utf-8",
    )
    (game / "lml" / "RDR2-DS5-Symbols").mkdir()
    (game / "lml" / "RDR2-DS5-Symbols" / "install.xml").write_text("<EasyInstall />", encoding="utf-8")
    return game


def write_pack(path: Path, fill: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    write_synthetic_ytd(path, [("button_30_img", payload(fill), 64, 64, 77)])


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        game = make_fake_game(root)
        ds5 = root / "ds5.ytd"
        ds4 = root / "ds4.ytd"
        write_pack(ds5, 0xA1)
        write_pack(ds4, 0xB2)

        foreign = game / "lml" / "stream" / "gamepad_icons_pc.ytd"
        write_pack(foreign, 0xCC)
        original_foreign = foreign.read_bytes()
        (game / "lml" / "stream" / "other_mod.ytd").write_bytes(b"keep-me")

        install_mod.install_pack(game, "ds5", ds5)
        marker = json.loads((game / "lml" / "stream" / install_mod.MARKER_NAME).read_text(encoding="utf-8"))
        assert marker["pack"] == "ds5"
        assert (game / "lml" / "stream" / install_mod.BACKUP_NAME).is_file()
        assert foreign.read_bytes() == ds5.read_bytes()
        assert not (game / "lml" / "RDR2-DS5-Symbols").exists()
        mods = (game / "lml" / "mods.xml").read_text(encoding="utf-8")
        assert "Other-Mod" in mods
        assert "RDR2-DS5-Symbols" not in mods
        assert (game / "lml" / "stream" / "other_mod.ytd").read_bytes() == b"keep-me"

        install_mod.install_pack(game, "ds4", ds4)
        marker = json.loads((game / "lml" / "stream" / install_mod.MARKER_NAME).read_text(encoding="utf-8"))
        assert marker["pack"] == "ds4"
        assert foreign.read_bytes() == ds4.read_bytes()
        assert (game / "lml" / "stream" / install_mod.BACKUP_NAME).is_file()

        install_mod.uninstall_pack(game)
        assert foreign.is_file()
        assert foreign.read_bytes() == original_foreign
        assert not (game / "lml" / "stream" / install_mod.MARKER_NAME).exists()
        assert not (game / "lml" / "stream" / install_mod.BACKUP_NAME).exists()
        assert (game / "lml" / "stream" / "other_mod.ytd").read_bytes() == b"keep-me"
        assert (game / "vfs.asi").is_file()
        assert (game / "dinput8.dll").is_file()
        print("install helper self-test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
