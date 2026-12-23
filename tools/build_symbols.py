#!/usr/bin/env python3
"""Build DualSense and DualShock 4 prompt packs from a local RDR2 install."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from create_glyph import render_options_rgba, write_png
from dds_bc3 import encode_bc3
from ytd_icons import YtdError, apply_system_button_icons, load_ytd, swap_playstation_icons

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
EXPORT = WORK / "export"
ICON_YTD = "gamepad_icons_pc.ytd"
GAME_PATHS = (
    "update_4.rpf/x64/data/cdimages/scaleform_platform_pc.rpf/gamepad_icons_pc.ytd",
    "update_4.rpf/x64/data/cdimages/scaleform_platform_pc/gamepad_icons_pc.ytd",
)
PACK_DIRS = {
    "ds5": ROOT / "lml" / "RDR2-DS5-Symbols" / "data",
    "ds4": ROOT / "lml" / "RDR2-DS4-Symbols" / "data",
}
DEFAULT_GAME_CANDIDATES = (
    Path(r"C:\Program Files\Rockstar Games\Red Dead Redemption 2"),
    Path(r"C:\Program Files (x86)\Steam\steamapps\common\Red Dead Redemption 2"),
    Path(r"D:\SteamLibrary\steamapps\common\Red Dead Redemption 2"),
    Path(r"E:\SteamLibrary\steamapps\common\Red Dead Redemption 2"),
    Path(r"F:\SteamLibrary\steamapps\common\Red Dead Redemption 2"),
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
    registry = _game_from_registry()
    if registry is not None:
        return registry
    return None


def _game_from_registry() -> Path | None:
    if os.name != "nt":
        return None
    try:
        import winreg
    except ImportError:
        return None
    keys = (
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Rockstar Games\Red Dead Redemption 2"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Rockstar Games\Red Dead Redemption 2"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Rockstar Games\Red Dead Redemption 2 Launcher"),
    )
    for hive, subkey in keys:
        try:
            with winreg.OpenKey(hive, subkey) as handle:
                for value_name in ("InstallFolder", "Install Folder", "InstallPath"):
                    try:
                        value, _ = winreg.QueryValueEx(handle, value_name)
                    except OSError:
                        continue
                    path = Path(str(value))
                    if (path / "RDR2.exe").is_file():
                        return path
        except OSError:
            continue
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
    search_roots = sorted(
        (path for path in ROOT.iterdir()
         if path.is_dir() and path.name.lower().startswith("openrage")),
        key=lambda path: path.name.lower(),
    )
    search_roots += [
        ROOT / "tools" / "openrage",
        ROOT / "work" / "openrage",
        Path.home() / "Downloads",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs",
    ]
    for root in search_roots:
        if not root.exists():
            continue
        matches = list(root.rglob("openrage.exe"))
        if matches:
            return matches[0]
    return None


def keys_ready() -> bool:
    candidates = [
        Path(os.environ.get("APPDATA", "")) / "openrage" / "rdr2.keys",
        Path.home() / "AppData" / "Roaming" / "openrage" / "rdr2.keys",
        ROOT / "rdr2.keys",
    ]
    return any(path.is_file() for path in candidates)


def ensure_rdr2_keys(openrage: Path, game: Path) -> None:
    if keys_ready():
        return
    if os.name != "nt":
        raise SystemExit(
            "OpenRAGE RDR2 keys are missing. Follow the setup at https://openrage.dev/rdr2/."
        )

    setup_script = ROOT / "tools" / "setup_openrage_keys.ps1"
    if not setup_script.is_file():
        raise SystemExit(f"OpenRAGE key setup script was not found: {setup_script}")

    windows_dir = Path(os.environ.get("WINDIR", r"C:\Windows"))
    shell_dir = "Sysnative" if os.environ.get("PROCESSOR_ARCHITEW6432") else "System32"
    powershell = windows_dir / shell_dir / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    print("OpenRAGE needs RDR2 keys before it can read the game archives.")
    result = subprocess.run(
        [
            str(powershell),
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(setup_script),
            "-OpenRage",
            str(openrage),
            "-Game",
            str(game),
        ],
        check=False,
    )
    if result.returncode == 2:
        raise SystemExit("OpenRAGE RDR2 key setup was canceled.")
    if result.returncode:
        raise SystemExit(
            "OpenRAGE RDR2 key setup failed. Review the message above, then run Install again."
        )
    if not keys_ready():
        raise SystemExit(
            "OpenRAGE finished key setup but its rdr2.keys file was not found. "
            "See https://openrage.dev/rdr2/."
        )


def validate_icon_ytd(path: Path) -> None:
    try:
        _, textures = load_ytd(path)
    except (OSError, YtdError) as exc:
        raise SystemExit(f"{path} is not a usable extracted icon dictionary: {exc}") from exc
    names = {texture.name for texture in textures}
    if "button_30_img" not in names or "ps4_button_30_img" not in names:
        raise SystemExit(f"{path} does not contain the expected Xbox and PlayStation icon slots")


def copy_export(source: Path, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    matches = [path for path in source.rglob(ICON_YTD) if path.is_file()]
    if not matches:
        raise SystemExit(f"{source} does not contain {ICON_YTD}")
    src = matches[0]
    validate_icon_ytd(src)
    dst = dest / ICON_YTD
    if src.resolve() != dst.resolve():
        shutil.copy2(src, dst)
    validate_icon_ytd(dst)
    return dst


def run_openrage(openrage: Path, args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(openrage), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def extract_with_openrage(openrage: Path, game: Path, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / ICON_YTD
    last_error = ""
    for vpath in GAME_PATHS:
        staging = dest / "_extract_tmp"
        if staging.exists():
            shutil.rmtree(staging)
        staging.mkdir(parents=True, exist_ok=True)
        result = run_openrage(
            openrage,
            ["extract", "--game", str(game), "-o", str(staging), vpath],
        )
        last_error = (result.stderr or result.stdout or "").strip()
        lowered = last_error.lower()
        if "no keys" in lowered or "encrypted" in lowered or "rdr2-keys" in lowered:
            shutil.rmtree(staging, ignore_errors=True)
            raise SystemExit(
                "OpenRAGE could not open the RDR2 archives because keys are not loaded.\n"
                "Start Story Mode once, then follow the OpenRAGE RDR2 key setup:\n"
                "  https://openrage.dev/rdr2/\n"
                "After the keys are saved, run Install again. Delete any memory dump afterwards."
            )
        matches = [path for path in staging.rglob(ICON_YTD) if path.is_file()]
        if result.returncode == 0 and matches:
            extracted = matches[0]
            try:
                validate_icon_ytd(extracted)
            except SystemExit as exc:
                last_error = str(exc)
                shutil.rmtree(staging, ignore_errors=True)
                continue
            shutil.copy2(extracted, out)
            shutil.rmtree(staging, ignore_errors=True)
            validate_icon_ytd(out)
            return out
        shutil.rmtree(staging, ignore_errors=True)
        if result.returncode == 0 and not matches:
            last_error = f"OpenRAGE reported success but did not write {ICON_YTD}"
    raise SystemExit(f"Could not extract {ICON_YTD}: {last_error or 'OpenRAGE extract failed'}")


def pack_variant(source_ytd: Path, dest_dir: Path, use_touchpad: bool) -> dict:
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_ytd = dest_dir / ICON_YTD
    shutil.copy2(source_ytd, dest_ytd)
    swapped = swap_playstation_icons(dest_ytd)
    options = encode_bc3(64, 64, render_options_rgba(64))
    apply_system_button_icons(dest_ytd, options, use_touchpad)
    write_png(WORK / "options.png", 64, 64, render_options_rgba(64))
    info = {"pairs": swapped}
    if use_touchpad:
        print("DualSense pack: touchpad on Toggle View, Options on the pause prompt")
    else:
        print("DualShock 4 pack: Share on Toggle View, Options on the pause prompt")
    for leftover in ("gamepad_icons_pc.gfx", "pm_settings_controls.ytd", "ds5_create.dds", "ds5_create.png"):
        path = dest_dir / leftover
        if path.is_file():
            path.unlink()
    return info


def built_ytd(pack: str) -> Path:
    return PACK_DIRS[pack] / ICON_YTD


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", help="Path to the Red Dead Redemption 2 install folder")
    parser.add_argument("--openrage", help="Path to openrage.exe")
    parser.add_argument("--from-export", help="Folder that already contains gamepad_icons_pc.ytd")
    parser.add_argument(
        "--pack",
        choices=("both", "ds5", "ds4"),
        default="both",
        help="Which pack to build (default: both)",
    )
    return parser.parse_args()


def ensure_source_ytd(args: argparse.Namespace) -> Path:
    EXPORT.mkdir(parents=True, exist_ok=True)
    cached = EXPORT / ICON_YTD
    if args.from_export:
        return copy_export(Path(args.from_export), EXPORT)
    if cached.is_file() and not args.game:
        validate_icon_ytd(cached)
        return cached
    game = find_game(args.game)
    if game is None:
        if cached.is_file():
            validate_icon_ytd(cached)
            return cached
        raise SystemExit("Could not find RDR2. Pass --game or set RDR2_GAME_DIR.")
    print(f"game: {game}")
    openrage = find_openrage(args.openrage)
    if openrage is None:
        if cached.is_file():
            print("OpenRAGE was not found; using the previously extracted YTD.")
            validate_icon_ytd(cached)
            return cached
        raise SystemExit(
            "OpenRAGE was not found. Install it from "
            "https://github.com/Two-Play/openRAGE/releases, extract its openrage folder "
            "beside Install-DS5.bat, then run the installer again. "
            "Alternatively, pass --openrage with the executable path or --from-export "
            "with a folder that already contains gamepad_icons_pc.ytd."
        )
    print(f"openrage: {openrage}")
    if not keys_ready():
        ensure_rdr2_keys(openrage, game)
    extracted = extract_with_openrage(openrage, game, EXPORT)
    print(f"extracted: {extracted.name}")
    return extracted


def main() -> int:
    args = parse_args()
    try:
        source = ensure_source_ytd(args)
        if args.pack in ("both", "ds5"):
            info = pack_variant(source, PACK_DIRS["ds5"], use_touchpad=True)
            print(f"DualSense pack: {info['pairs']} Xbox textures now use PlayStation art")
        if args.pack in ("both", "ds4"):
            info = pack_variant(source, PACK_DIRS["ds4"], use_touchpad=False)
            print(f"DualShock 4 pack: {info['pairs']} Xbox textures now use PlayStation art")
    except YtdError as exc:
        raise SystemExit(str(exc)) from exc
    print("Built prompt packs under lml/. Run Install-DS5.bat or Install-DS4.bat next.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
