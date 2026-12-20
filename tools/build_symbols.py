#!/usr/bin/env python3
"""Build DualSense and DualShock 4 LML prompt packs from a local RDR2 install."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from create_glyph import write_create_png
from gfx_icons import CREATE_IMAGE_NAME, GfxError, load_gfx, patch_file

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
EXPORT = WORK / "export"
ICON_FILES = (
    "gamepad_icons_pc.gfx",
    "gamepad_icons_pc.ytd",
    "pm_settings_controls.ytd",
)
GAME_PATHS = {
    "gamepad_icons_pc.gfx": (
        "update_4.rpf/x64/data/cdimages/scaleform_platform_pc/gamepad_icons_pc.gfx",
        "update:/x64/data/cdimages/scaleform_platform_pc/gamepad_icons_pc.gfx",
    ),
    "gamepad_icons_pc.ytd": (
        "update_4.rpf/x64/data/cdimages/scaleform_platform_pc/gamepad_icons_pc.ytd",
        "update:/x64/data/cdimages/scaleform_platform_pc/gamepad_icons_pc.ytd",
    ),
    "pm_settings_controls.ytd": (
        "update_4.rpf/x64/textures/ui/ui_platform/pm_settings_controls.ytd",
        "update:/x64/textures/ui/ui_platform/pm_settings_controls.ytd",
    ),
}
DEFAULT_GAME_CANDIDATES = (
    Path(r"C:\Program Files\Rockstar Games\Red Dead Redemption 2"),
    Path(r"C:\Program Files (x86)\Steam\steamapps\common\Red Dead Redemption 2"),
    Path(r"D:\SteamLibrary\steamapps\common\Red Dead Redemption 2"),
    Path(r"E:\SteamLibrary\steamapps\common\Red Dead Redemption 2"),
)


def find_game(explicit: str | None) -> Path | None:
    if explicit:
        path = Path(explicit)
        if (path / "RDR2.exe").is_file():
            return path
        raise SystemExit(f"RDR2.exe was not found in {path}")
    env = os.environ.get("RDR2_GAME_DIR")
    if env and (Path(env) / "RDR2.exe").is_file():
        return Path(env)
    for candidate in DEFAULT_GAME_CANDIDATES:
        if (candidate / "RDR2.exe").is_file():
            return candidate
    return None


def find_openrage(explicit: str | None) -> Path | None:
    if explicit:
        path = Path(explicit)
        if path.is_file():
            return path
        raise SystemExit(f"OpenRAGE was not found at {path}")
    for name in ("openrage.exe", "openrage"):
        found = shutil.which(name)
        if found:
            return Path(found)
    return None


def copy_export(source: Path, dest: Path) -> list[str]:
    dest.mkdir(parents=True, exist_ok=True)
    copied = []
    for name in ICON_FILES:
        matches = list(source.rglob(name))
        if not matches:
            continue
        shutil.copy2(matches[0], dest / name)
        copied.append(name)
    return copied


def run_openrage(openrage: Path, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(openrage), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def extract_with_openrage(openrage: Path, game: Path, dest: Path) -> list[str]:
    dest.mkdir(parents=True, exist_ok=True)
    extracted = []
    for name, vpaths in GAME_PATHS.items():
        out = dest / name
        last_error = ""
        ok = False
        for vpath in vpaths:
            result = run_openrage(
                openrage,
                ["extract", "--game", str(game), "-o", str(dest), vpath],
            )
            matches = list(dest.rglob(name))
            if result.returncode == 0 and matches:
                if matches[0] != out:
                    shutil.copy2(matches[0], out)
                ok = True
                break
            last_error = (result.stderr or result.stdout or "").strip()
            if "no keys" in last_error.lower() or "encrypted" in last_error.lower():
                raise SystemExit(
                    "OpenRAGE could not open the RDR2 archives because keys are not loaded.\n"
                    "Start Story Mode, dump RDR2.exe, then run:\n"
                    '  openrage rdr2-keys --dump <dump file> "<game folder>"\n'
                    "Delete the dump afterwards. See https://openrage.dev/rdr2/"
                )
        if ok:
            extracted.append(name)
        else:
            print(f"warning: could not extract {name}: {last_error}", file=sys.stderr)
    return extracted


def require_core_files(export_dir: Path) -> None:
    missing = [name for name in ("gamepad_icons_pc.gfx", "gamepad_icons_pc.ytd") if not (export_dir / name).is_file()]
    if missing:
        raise SystemExit(
            "Missing exported files: "
            + ", ".join(missing)
            + "\nExport them from your own RDR2 install with OpenRAGE, or pass --from-export."
        )


def pack_variant(export_dir: Path, dest_dir: Path, use_create: bool) -> dict:
    data_dir = dest_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    gfx_info = patch_file(
        export_dir / "gamepad_icons_pc.gfx",
        data_dir / "gamepad_icons_pc.gfx",
        use_create=use_create,
    )
    shutil.copy2(export_dir / "gamepad_icons_pc.ytd", data_dir / "gamepad_icons_pc.ytd")
    settings = export_dir / "pm_settings_controls.ytd"
    if settings.is_file():
        shutil.copy2(settings, data_dir / "pm_settings_controls.ytd")
    if use_create:
        write_create_png(data_dir / "ds5_create.png")
        write_create_png(WORK / "create.png")
        if not gfx_info["create_applied"]:
            print(
                "warning: DualSense pack patched PlayStation slots, but no Share "
                "image name was found, so the Create glyph was not wired into the GFX.",
                file=sys.stderr,
            )
        else:
            print(
                "note: DualSense pack retargeted the Share slot to "
                f"{CREATE_IMAGE_NAME}. Add a matching texture named "
                f"{CREATE_IMAGE_NAME} to gamepad_icons_pc.ytd if the Create "
                "prompt is blank in-game. The generated PNG is in the pack data folder."
            )
    return gfx_info


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", help="Path to the Red Dead Redemption 2 install folder")
    parser.add_argument("--openrage", help="Path to openrage.exe")
    parser.add_argument("--from-export", help="Folder that already contains exported icon files")
    parser.add_argument(
        "--pack",
        choices=("both", "ds5", "ds4"),
        default="both",
        help="Which LML pack to build (default: both)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    EXPORT.mkdir(parents=True, exist_ok=True)

    if args.from_export:
        copied = copy_export(Path(args.from_export), EXPORT)
        print("copied from export:", ", ".join(copied) if copied else "(none)")
    else:
        game = find_game(args.game)
        if game is None:
            raise SystemExit("Could not find RDR2. Pass --game or set RDR2_GAME_DIR.")
        print(f"game: {game}")
        openrage = find_openrage(args.openrage)
        if openrage is None:
            raise SystemExit(
                "OpenRAGE was not found. Install it from "
                "https://github.com/Two-Play/openRAGE/releases, set up RDR2 keys, "
                "then re-run with --openrage, or export the icon files yourself "
                "and pass --from-export."
            )
        print(f"openrage: {openrage}")
        extracted = extract_with_openrage(openrage, game, EXPORT)
        print("extracted:", ", ".join(extracted) if extracted else "(none)")

    require_core_files(EXPORT)
    # Fail early if the GFX is the wrong movie.
    load_gfx(EXPORT / "gamepad_icons_pc.gfx")

    try:
        if args.pack in ("both", "ds5"):
            info = pack_variant(EXPORT, ROOT / "lml" / "RDR2-DS5-Symbols", use_create=True)
            print(f"DualSense pack: {info['pairs']} Xbox slots now use PlayStation art")
        if args.pack in ("both", "ds4"):
            info = pack_variant(EXPORT, ROOT / "lml" / "RDR2-DS4-Symbols", use_create=False)
            print(f"DualShock 4 pack: {info['pairs']} Xbox slots now use PlayStation art")
    except GfxError as exc:
        raise SystemExit(str(exc)) from exc

    print("Built LML data folders under lml/. Copy one pack into the game's lml directory.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
