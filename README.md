# RDR2 DualSense Symbols

Button-prompt mod for **Red Dead Redemption 2** on PC. It makes the game show DualSense symbols, with an optional DualShock 4 pack, while the pad is presented to the game as a virtual Xbox 360 controller.

This repository only changes on-screen symbols. Adaptive triggers, haptics, light bar, and Xbox 360 emulation come from a companion tool.

## Legal and safe use

- This is an unofficial community project. It is not made, endorsed, or supported by Rockstar Games. Red Dead Redemption 2, Rockstar Games names and marks, and any game content remain the property of their respective owners.
- You need your own valid, lawfully obtained license for Red Dead Redemption 2 to install and use a mod with the game. This project does not include the game, provide access to it, or replace its license.
- Use this mod only in offline single-player. Never use it in Red Dead Online or any other online or multiplayer mode. Disable or remove it before going online; using mods online may put your account at risk.
- Do not redistribute Rockstar game files, extracted game assets, or other third-party material unless you have permission to do so. Being a private or non-commercial uploader does not by itself grant permission.
- The included license applies only to original project material that its author has the right to license. It does not grant rights to Rockstar's or other parties' intellectual property, and it cannot authorize redistribution of material they own.
- Before publishing a mod package, check that every included file is yours or explicitly licensed for redistribution, get any required permissions, and follow the current rules of the hosting site. Nexus Mods' [File Submission Guidelines](https://help.nexusmods.com/article/28-file-submission-guidelines) specifically restrict submissions containing copyrighted game files or images without permission. Check [Rockstar's legal information](https://www.rockstargames.com/legal) and the destination site's current terms as well.

This notice is informational, not legal advice or a guarantee that a mod or upload is lawful or accepted by a platform.

## Why this exists

RDR2 on PC draws Xbox prompts whenever it sees an XInput / Xbox 360 controller. DualSense does not work as a native DualSense device in this game, so players usually use one of these:

| Companion | What it does | DualSense features |
| --- | --- | --- |
| [Native DualSense Support](https://www.nexusmods.com/reddeadredemption2/mods/11482?tab=description) | Emulates an Xbox 360 controller and adds game-driven DualSense feedback | Adaptive triggers, haptics, light bar, and related effects |
| [DS4Windows](https://ds4-windows.com/) | Emulates an Xbox 360 controller so the pad works in-game | Basic input and rumble only |

Both paths make the controller work. Both also make RDR2 show Xbox glyphs. This mod replaces those glyphs with PlayStation / DualSense symbols.

Use **one** controller tool at a time. Native DualSense Support asks you not to run DS4Windows, DSX, or Steam Input for PlayStation controllers alongside it.

This project does not copy code or assets from Native DualSense Support.

## Features

- DualSense prompt pack as the default, including a Create glyph instead of Share
- Optional DualShock 4 pack that keeps Share
- Lenny's Mod Loader packages, so original game archives stay untouched
- Local build scripts that take icon files from **your** RDR2 install
- Story Mode only

## Requirements

Players need:

- Windows 10 or 11, 64-bit
- Red Dead Redemption 2 on PC, Story Mode
- A DualSense, DualSense Edge, or DualShock 4
- [ScriptHookRDR2](https://www.dev-c.com/rdr2/scripthookrdr2/) (`ScriptHookRDR2.dll` and the ASI loader `dinput8.dll`)
- [Lenny's Mod Loader](https://www.rdr2mods.com/) (`vfs.asi`, `lml.ini`, and the `lml` folder)
- Either Native DualSense Support **or** DS4Windows

ScriptHookRDR2 is already required by Native DualSense Support. This mod does not bundle ScriptHookRDR2, Lenny's Mod Loader, ViGEm, Native DualSense Support, or DS4Windows.

Do not load this mod in Red Dead Online. ScriptHookRDR2 closes the game if multiplayer starts.

## Install

1. Install ScriptHookRDR2. Copy `ScriptHookRDR2.dll` and `dinput8.dll` next to `RDR2.exe`.
2. Install Lenny's Mod Loader. `vfs.asi` must sit in the same folder as `RDR2.exe`.
3. Install Native DualSense Support **or** set up DS4Windows for Xbox 360 emulation. Do not run both.
4. Build or download this mod's LML package. See [Build from your game files](#build-from-your-game-files).
5. Copy **one** of these folders into the game's `lml` directory:
   - `lml/RDR2-DS5-Symbols` (default, DualSense / Create)
   - `lml/RDR2-DS4-Symbols` (optional, DualShock 4 / Share)
6. Enable that pack in Lenny's Mod Loader. If `lml/mods.xml` exists, the pack must be listed with `<Enabled>true</Enabled>`. LML Mod Manager writes that file. A manual entry looks like this:

```xml
<?xml version="1.0" encoding="utf-8"?>
<ModsManager>
  <Mods>
    <Mod folder="RDR2-DS5-Symbols">
      <Name>RDR2 DualSense Symbols</Name>
      <Enabled>true</Enabled>
      <Overwrite>true</Overwrite>
      <DisabledGroups />
    </Mod>
  </Mods>
  <LoadOrder>
    <Mod>RDR2-DS5-Symbols</Mod>
  </LoadOrder>
</ModsManager>
```

7. Start Story Mode. HUD prompts, the weapon wheel, and the pause-menu controller diagram should show PlayStation symbols.

If you use the Steam version, disable Steam Input for RDR2 while using Native DualSense Support or DS4Windows. Steam Input also presents a virtual Xbox pad and can fight the companion tool.

## Uninstall

Delete `lml/RDR2-DS5-Symbols` or `lml/RDR2-DS4-Symbols` from the game folder. Original archives are unchanged.

## Build from your game files

The GitHub repository does **not** contain Rockstar icon files. Build the LML payload on your own PC from your own install.

You need:

- VS Code or any editor
- Python 3.10 or newer
- [OpenRAGE](https://github.com/Two-Play/openRAGE/releases) for extracting RDR2 archives
- A legal RDR2 install

OpenRAGE needs RDR2 archive keys from your own game. Those keys exist only while the game is running. Follow the [OpenRAGE RDR2 setup](https://openrage.dev/rdr2/) once: start Story Mode, create a memory dump of `RDR2.exe`, then run `openrage rdr2-keys --dump <dump file> "<game folder>"`. Delete the dump afterwards. Then:

```powershell
python tools/build_symbols.py --game "C:\Program Files\Rockstar Games\Red Dead Redemption 2"
```

If OpenRAGE is not on `PATH`, pass it explicitly:

```powershell
python tools/build_symbols.py --game "C:\Program Files\Rockstar Games\Red Dead Redemption 2" --openrage "C:\Tools\openrage.exe"
```

If you already exported the icon files, skip extraction:

```powershell
python tools/build_symbols.py --from-export "D:\rdr2-export"
```

The export folder must contain:

- `gamepad_icons_pc.gfx`
- `gamepad_icons_pc.ytd`
- `pm_settings_controls.ytd` if you want the pause-menu controller diagram updated as well

The script writes generated files into:

- `lml/RDR2-DS5-Symbols/data/`
- `lml/RDR2-DS4-Symbols/data/`

Those generated files stay on your machine. They are gitignored and must not be committed.

### What the build does

RDR2's PC icon dictionary already contains Xbox textures (`button_N_img`) and PlayStation textures (`ps4_button_N_img`). When the game thinks an Xbox pad is connected, it draws the Xbox slots. The build copies each PlayStation texture onto the matching Xbox slot, so Xbox prompts show PlayStation art from your own game files. The Scaleform movie stays unchanged.

The DualSense pack then replaces the View / Share texture (`button_38_img`) with an original Create glyph drawn by this project. The DualShock 4 pack keeps Share.

The pause-menu controller diagram comes from `pm_settings_controls.ytd`. The build copies that file through from your game. If the diagram still looks like an Xbox pad, that texture still needs a DualSense redraw.

## Development

VS Code is enough for this repository. There is no C++ plugin in v1, so the ScriptHookRDR2 SDK and Visual Studio are not required.

If a later version adds an ASI, for example to switch glyphs only while a DualSense is present, that would need the [ScriptHookRDR2 SDK](https://www.dev-c.com/rdr2/scripthookrdr2/) and MSVC Build Tools. VS Code could still be the editor.

Useful commands:

```powershell
python tools/build_symbols.py --help
python tools/pack_release.py
```

`pack_release.py` builds a Nexus / GitHub zip that contains the LML metadata, license, README, and build scripts. It does not bundle ScriptHookRDR2, Lenny's Mod Loader, or extracted game files. End users still run `build_symbols.py` against their own install, unless a later official release includes locally built payloads that you are allowed to distribute.

## Hosting

Official sources:

- GitHub: [https://github.com/DerDomml/RDR2-DS5-Symbols](https://github.com/DerDomml/RDR2-DS5-Symbols)
- Nexus Mods: the official page for this mod, once it is published

Release packaging notes for the author are in [docs/RELEASE.md](docs/RELEASE.md). Do not reupload this mod to other sites.

## Compatibility notes

- Story Mode only
- One controller tool at a time
- Other mods that replace `gamepad_icons_pc.ytd`, `gamepad_icons_pc.gfx`, or `pm_settings_controls.ytd` will conflict
- Game updates can change icon files; rebuild after a title update
- Native DualSense Support and DS4Windows are independent projects; install and update them from their own pages

## License

Copyright (c) 2026 DerDomml. All rights reserved except as granted in [LICENSE](LICENSE).

This is **not** an open-source license. You may use the mod for personal, non-profit play. You may not redistribute it, reupload it, sell it, or publish modified copies.

A public GitHub repository still allows other GitHub users to view and fork the repo **on GitHub** under GitHub's Terms of Service. That platform permission is not a license to redistribute the mod elsewhere. Uploading to Nexus Mods grants Nexus a license to host and deliver that file.

See [NOTICE](NOTICE) for trademarks and third-party credits.
