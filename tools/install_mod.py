#!/usr/bin/env python3
"""Install, switch, or remove DualSense / DualShock 4 prompt symbols."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

from build_symbols import PACK_DIRS, find_game

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "symbols.ini"
STREAM_YTD = "gamepad_icons_pc.ytd"
MARKER_NAME = "RDR2-DS5-Symbols.installed"
BACKUP_NAME = "gamepad_icons_pc.ytd.symbols-backup"
PACK_FOLDERS = ("RDR2-DS5-Symbols", "RDR2-DS4-Symbols")
PACK_LABELS = {"ds5": "DualSense", "ds4": "DualShock 4"}


class InstallError(RuntimeError):
    pass


def read_config() -> dict[str, str]:
    values = {"pack": "ds5", "game": ""}
    if not CONFIG_PATH.is_file():
        return values
    for raw in CONFIG_PATH.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(";"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip().lower()] = value.strip().strip('"')
    pack = values.get("pack", "ds5").lower()
    if pack not in PACK_LABELS:
        values["pack"] = "ds5"
    return values


def write_config(pack: str, game: str | None = None) -> None:
    current = read_config()
    if pack:
        current["pack"] = pack
    if game is not None:
        current["game"] = game
    CONFIG_PATH.write_text(
        "# pack is ds5 for DualSense / touchpad, or ds4 for DualShock 4 / Share.\n"
        f"pack={current['pack']}\n"
        f"game={current.get('game', '')}\n",
        encoding="utf-8",
    )


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def stream_dir(game: Path) -> Path:
    return game / "lml" / "stream"


def marker_path(game: Path) -> Path:
    return stream_dir(game) / MARKER_NAME


def backup_path(game: Path) -> Path:
    return stream_dir(game) / BACKUP_NAME


def read_marker(game: Path) -> dict | None:
    path = marker_path(game)
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"pack": "unknown"}


def write_marker(game: Path, pack: str, installed_hash: str, had_backup: bool) -> None:
    marker_path(game).write_text(
        json.dumps(
            {
                "mod": "RDR2-DS5-Symbols",
                "pack": pack,
                "sha256": installed_hash,
                "backup": had_backup,
                "file": STREAM_YTD,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def check_runtime(game: Path) -> list[str]:
    warnings: list[str] = []
    if not (game / "RDR2.exe").is_file():
        raise InstallError(f"RDR2.exe was not found in {game}")
    missing = []
    if not (game / "dinput8.dll").is_file():
        missing.append("dinput8.dll (ASI loader)")
    if not (game / "vfs.asi").is_file():
        missing.append("vfs.asi (Lenny's Mod Loader)")
    if not (game / "lml").is_dir():
        missing.append("the lml folder (Lenny's Mod Loader)")
    if missing:
        raise InstallError(
            "This mod needs Lenny's Mod Loader and an ASI loader.\n"
            "Missing: " + ", ".join(missing) + "\n"
            "Install Lenny's Mod Loader, and copy dinput8.dll next to RDR2.exe.\n"
            "Native DualSense Support already needs ScriptHookRDR2, which includes that ASI loader."
        )
    has_nds = (game / "RDR2DualSense.asi").is_file()
    has_ds4windows = any(
        (Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / name).exists()
        for name in ("DS4Windows", "DS4Windows\\DS4Windows.exe")
    )
    if not has_nds and not has_ds4windows:
        warnings.append(
            "No DualSense helper was detected. Install Native DualSense Support or DS4Windows "
            "so the pad works in RDR2. This mod only changes the on-screen symbols."
        )
    return warnings


def built_pack_ytd(pack: str) -> Path:
    return PACK_DIRS[pack] / STREAM_YTD


def ensure_built(
    pack: str,
    game: Path,
    openrage: str | None,
    from_export: str | None,
    rebuild: bool = False,
) -> Path:
    dest = built_pack_ytd(pack)
    from build_symbols import EXPORT, ICON_YTD, PACK_DIRS, ensure_source_ytd, pack_variant
    from create_glyph import render_options_rgba
    from dds_bc3 import encode_bc3
    from ytd_icons import YtdError, system_button_icons_match

    class Args:
        pass

    args = Args()
    args.game = str(game)
    args.openrage = openrage
    args.from_export = from_export
    args.pack = pack
    dest_ready = dest.is_file() and dest.stat().st_size > 0
    if dest_ready:
        try:
            from build_symbols import validate_icon_ytd

            validate_icon_ytd(dest)
            dest_ready = system_button_icons_match(
                dest, encode_bc3(64, 64, render_options_rgba(64)), use_touchpad=(pack == "ds5")
            )
        except (SystemExit, YtdError):
            dest_ready = False
    try:
        source = ensure_source_ytd(args)
    except SystemExit as exc:
        if dest_ready and not rebuild:
            print(f"note: {exc}")
            print(f"Using the already built {PACK_LABELS[pack]} file.")
            return dest
        if dest.is_file() and not dest_ready:
            raise InstallError(
                f"The cached {PACK_LABELS[pack]} file needs rebuilding with the current prompts.\n{exc}"
            ) from exc
        raise InstallError(str(exc)) from exc

    source_newer = dest_ready and source.is_file() and source.stat().st_mtime > dest.stat().st_mtime
    cached = EXPORT / ICON_YTD
    cache_newer = dest_ready and cached.is_file() and cached.stat().st_mtime > dest.stat().st_mtime
    if dest_ready and not rebuild and not source_newer and not cache_newer:
        return dest
    try:
        pack_variant(source, PACK_DIRS[pack], use_touchpad=(pack == "ds5"))
    except (SystemExit, YtdError) as exc:
        raise InstallError(str(exc)) from exc
    if not dest.is_file():
        raise InstallError(f"Build finished but {dest} is missing.")
    return dest


def remove_legacy_pack_files(game: Path) -> None:
    lml = game / "lml"
    stream = stream_dir(game)
    leftover_stream = stream / "pm_settings_controls.ytd"
    marker = read_marker(game)
    if leftover_stream.is_file() and marker is not None:
        leftover_stream.unlink()
    for folder_name in PACK_FOLDERS:
        folder = lml / folder_name
        if folder.is_dir():
            shutil.rmtree(folder)
    mods_xml = lml / "mods.xml"
    if mods_xml.is_file():
        text = mods_xml.read_text(encoding="utf-8", errors="replace")
        if any(name in text for name in PACK_FOLDERS):
            # Leave other mods alone. Drop only this project's package entries.
            lines = text.splitlines(keepends=True)
            kept = []
            skip_block = False
            for line in lines:
                if "<Mod folder=" in line and any(name in line for name in PACK_FOLDERS):
                    skip_block = True
                    continue
                if skip_block:
                    if "</Mod>" in line:
                        skip_block = False
                    continue
                if any(f"<Mod>{name}</Mod>" in line for name in PACK_FOLDERS):
                    continue
                kept.append(line)
            mods_xml.write_text("".join(kept), encoding="utf-8")


def install_pack(game: Path, pack: str, source_ytd: Path) -> None:
    stream = stream_dir(game)
    stream.mkdir(parents=True, exist_ok=True)
    target = stream / STREAM_YTD
    marker = read_marker(game)
    backup = backup_path(game)
    had_backup = backup.is_file()

    if target.is_file() and marker is None and not had_backup:
        shutil.copy2(target, backup)
        had_backup = True
        print(f"Backed up the existing {STREAM_YTD} to {backup.name}")
    elif target.is_file() and marker is None and had_backup:
        print(f"Keeping the existing backup {backup.name}")
        had_backup = True

    shutil.copy2(source_ytd, target)
    write_marker(game, pack, file_sha256(target), had_backup)
    remove_legacy_pack_files(game)
    print(f"Installed {PACK_LABELS[pack]} symbols into {target}")


def uninstall_pack(game: Path) -> None:
    stream = stream_dir(game)
    target = stream / STREAM_YTD
    marker = read_marker(game)
    backup = backup_path(game)

    if marker is None and not backup.is_file() and not any((game / "lml" / name).exists() for name in PACK_FOLDERS):
        leftover = stream / "pm_settings_controls.ytd"
        if leftover.is_file() and target.is_file():
            print("No install marker was found. Leaving lml/stream files in place so other mods are not removed.")
        else:
            print("This mod does not appear to be installed.")
        remove_legacy_pack_files(game)
        return

    if backup.is_file():
        shutil.copy2(backup, target)
        backup.unlink()
        print(f"Restored the previous {STREAM_YTD}")
    elif target.is_file() and marker is not None:
        current_hash = file_sha256(target)
        if marker.get("sha256") in (None, current_hash, "unknown") or marker.get("mod") == "RDR2-DS5-Symbols":
            target.unlink()
            print(f"Removed {target}")
        else:
            print(f"Left {target} in place because it no longer matches this mod.")
    leftover = stream / "pm_settings_controls.ytd"
    if leftover.is_file() and marker is not None:
        leftover.unlink()
        print(f"Removed leftover {leftover.name}")
    if marker_path(game).is_file():
        marker_path(game).unlink()
    remove_legacy_pack_files(game)
    print("Uninstalled RDR2 DualSense Symbols. Other mods and game archives were left alone.")


def resolve_game(explicit: str | None) -> Path:
    config = read_config()
    game = find_game(explicit or config.get("game") or None)
    if game is None:
        raise InstallError(
            "Could not find Red Dead Redemption 2. Re-run with --game \"<folder that contains RDR2.exe>\"."
        )
    return game


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "uninstall", "status"))
    parser.add_argument("--pack", choices=("ds5", "ds4"), help="ds5 = DualSense, ds4 = DualShock 4")
    parser.add_argument("--game", help="Path to the Red Dead Redemption 2 install folder")
    parser.add_argument("--openrage", help="Path to openrage.exe")
    parser.add_argument("--from-export", help="Folder that already contains gamepad_icons_pc.ytd")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild the pack even if it already exists")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        game = resolve_game(args.game)
        if args.action == "status":
            marker = read_marker(game)
            print(f"game: {game}")
            print(f"installed: {marker['pack'] if marker else 'no'}")
            return 0
        if args.action == "uninstall":
            uninstall_pack(game)
            return 0

        pack = args.pack or read_config().get("pack", "ds5")
        warnings = check_runtime(game)
        for warning in warnings:
            print("note:", warning)
        if args.rebuild:
            built = built_pack_ytd(pack)
            if built.is_file():
                built.unlink()
        source = ensure_built(pack, game, args.openrage, args.from_export, rebuild=args.rebuild)
        install_pack(game, pack, source)
        saved_game = str(game)
        temp_root = Path(os.environ.get("TEMP", "")).resolve() if os.environ.get("TEMP") else None
        if temp_root and temp_root in game.resolve().parents:
            saved_game = read_config().get("game", "")
        write_config(pack, saved_game)
        print("Start Story Mode and press the controller. Keyboard glyphs can appear until the pad is used.")
        return 0
    except InstallError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
