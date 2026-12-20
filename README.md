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
| [Steam Input](https://store.steampowered.com/controller/) | Can configure a DualSense to appear as a virtual Xbox 360 controller | Steam Input behavior; no adaptive trigger support from this mod setup |

All of these paths make the controller work and make RDR2 show Xbox glyphs. This mod replaces those glyphs with PlayStation / DualSense symbols.

**Controller setup:**

1. Install [DS4Windows](https://ds4-windows.com/) and enable its virtual Xbox 360 controller option, or
2. Install [Native DualSense Support](https://www.nexusmods.com/reddeadredemption2/mods/11482) from Nexus Mods and follow its installation instructions, or
3. Use [Steam Input](https://store.steampowered.com/controller/) with **Red Dead Redemption 2** in your Steam library. Enable controller support and choose or create a DualSense/Xbox 360-compatible controller configuration.

Only the [Nexus Mods Native DualSense Support](https://www.nexusmods.com/reddeadredemption2/mods/11482) provides adaptive trigger support. DS4Windows and Steam Input do not add adaptive trigger support for this mod setup.

Use **one** controller tool at a time. Native DualSense Support asks you not to run DS4Windows, DSX, or Steam Input for PlayStation controllers alongside it.

Connect the DualSense by **USB or Bluetooth, not both at once**. USB is the more reliable path. If the pad is paired over Bluetooth and you also plug in the cable, Windows can keep both links alive. Native DualSense Support may then create the virtual Xbox 360 controller without forwarding buttons or sticks. Disconnect one path, then start Story Mode again.

This project does not copy code or assets from Native DualSense Support.

## What you need first

1. Windows 10 or 11, 64-bit
2. Your own copy of Red Dead Redemption 2 on PC
3. A DualSense, DualSense Edge, or DualShock 4
4. One controller helper: **[Native DualSense Support](https://www.nexusmods.com/reddeadredemption2/mods/11482), [DS4Windows](https://ds4-windows.com/), or [Steam Input](https://store.steampowered.com/controller/)**
5. **Lenny's Mod Loader**, plus an ASI loader file named `dinput8.dll` next to `RDR2.exe`
6. **Python 3.10 or newer** from [python.org](https://www.python.org/downloads/). Tick **Add python.exe to PATH** during setup.
7. **OpenRAGE** from [GitHub releases](https://github.com/Two-Play/openRAGE/releases), used once to read icon files from your own game

Native DualSense Support already asks for ScriptHookRDR2. That package includes `dinput8.dll`. This symbols mod does not run scripts. DS4Windows users still need `dinput8.dll` so Lenny's Mod Loader can start.

This project does not bundle ScriptHookRDR2, Lenny's Mod Loader, ViGEm, Native DualSense Support, DS4Windows, Python, or OpenRAGE.

Do not load this mod in Red Dead Online.

## Install

1. Install your controller helper and Lenny's Mod Loader. After that, the game folder should contain `RDR2.exe`, `dinput8.dll`, `vfs.asi`, and an `lml` folder.
2. Install Python and OpenRAGE if they are not already on this PC.
3. Set up OpenRAGE RDR2 keys once. Follow [OpenRAGE RDR2 setup](https://openrage.dev/rdr2/). Start Story Mode if the setup asks for it, then close the game. Delete any memory dump afterwards.
4. Unzip this mod to a normal folder such as Documents or Downloads. Do not unzip it into the game folder.
5. Double-click **Install-DS5.bat** for DualSense symbols, or **Install-DS4.bat** for DualShock 4 symbols.
6. If Windows asks for permission, choose **Yes**. The game folder is often protected.
7. Wait until the window says the symbols were installed. The first run builds the icon file from your own game.
8. Connect the DualSense by USB or Bluetooth, not both. Then start Story Mode and press the controller. Keyboard symbols at the first menu are normal if you clicked with the mouse.

The installer:

- finds the game folder
- checks for Lenny's Mod Loader and `dinput8.dll`
- builds `gamepad_icons_pc.ytd` from your game if needed
- copies that file to `lml\stream`
- keeps a backup if another mod already had a `gamepad_icons_pc.ytd` there

`Configure.bat` asks whether you want DualSense or DualShock 4, then installs that choice.

## Switch DualSense and DualShock 4

Double-click the other install file:

- **Install-DS5.bat** for DualSense, including the touchpad glyph on Toggle View and Options on pause
- **Install-DS4.bat** for DualShock 4, which keeps Share on Toggle View and uses Options on pause

`symbols.ini` stores the last choice as `pack=ds5` or `pack=ds4`. Switching replaces the same stream file, so the two packs do not stay installed together. After a game update, run the install file again so the icons are rebuilt from the updated game.

## Uninstall

1. Double-click **Uninstall.bat**.
2. Choose **Yes** if Windows asks for permission.
3. Start the game if you want to confirm the original Xbox symbols are back.

Uninstall removes this mod's stream file and leftover pack folders. If it backed up another mod's `gamepad_icons_pc.ytd`, that file is restored. Lenny's Mod Loader, ScriptHook files, other mods, and the original game archives stay in place.

## If something goes wrong

- **Python was not found.** Reinstall Python and tick Add python.exe to PATH, then run the install file again.
- **OpenRAGE was not found.** Download OpenRAGE, extract it, and either add it to PATH or keep `openrage.exe` in this mod's folder.
- **OpenRAGE could not open the archives.** Finish the RDR2 key setup, then run Install again.
- **The window closes with a permission error.** Right-click the install file and choose Run as administrator.
- **Prompts are still Xbox.** Confirm [Native DualSense Support](https://www.nexusmods.com/reddeadredemption2/mods/11482), [DS4Windows](https://ds4-windows.com/), or [Steam Input](https://store.steampowered.com/controller/) is configured and running, then press a controller button in Story Mode.
- **The virtual Xbox 360 controller appears, but the game does not respond.** This symbols mod does not read the pad. Your selected controller helper does. Use one connection only, USB or Bluetooth. If you use Native DualSense Support or DS4Windows, keep Steam Input disabled for Red Dead Redemption 2; if you use Steam Input, enable it for the game and start Story Mode again.
- **The pause-menu controller picture still looks like an Xbox pad.** This version only replaces the HUD / prompt icons in `gamepad_icons_pc.ytd`.

## What the build does

RDR2's PC icon dictionary already contains Xbox textures (`button_N_img`) and PlayStation textures (`ps4_button_N_img`). When the game thinks an Xbox pad is connected, it draws the Xbox slots. The build copies each PlayStation texture onto the matching Xbox slot, so face buttons, shoulders, and triggers show PlayStation art from your own game files. The Scaleform movie stays unchanged.

Rockstar's PlayStation twins follow pad position: `ps4_button_38_img` is Share and `ps4_button_39_img` is the touchpad. On PC the HUD still uses Xbox actions: `button_38_img` is Menu (pause) and `button_39_img` is View (Toggle View). After the copy, the build puts an original Options glyph on the pause slot. The DualSense pack keeps the touchpad glyph on Toggle View, which may also respond to Create depending on the controller helper's bindings. The DualShock 4 pack puts Share there.

The GitHub repository and public zip do **not** contain Rockstar icon files. The generated `.ytd` stays on your machine.

## Developer build

Players can ignore this section and use the install files above.

```powershell
python tools/build_symbols.py --game "C:\Program Files\Rockstar Games\Red Dead Redemption 2"
python tools/install_mod.py install --pack ds5 --game "C:\Program Files\Rockstar Games\Red Dead Redemption 2"
python tools/test_ytd_icons.py
python tools/test_install_mod.py
python tools/pack_release.py
```

If OpenRAGE is not on `PATH`, pass `--openrage`. If `gamepad_icons_pc.ytd` is already extracted, pass `--from-export`.

OpenRAGE is only needed to extract that YTD from the game archives. Texture swapping is done in Python.

There is no C++ plugin, so the ScriptHookRDR2 SDK and Visual Studio are not required.

## Hosting

Official sources:

- GitHub: [https://github.com/DerDomml/RDR2-DS5-Symbols](https://github.com/DerDomml/RDR2-DS5-Symbols)
- Nexus Mods: the official page for this mod, once it is published

Release packaging notes for the author are in [docs/RELEASE.md](docs/RELEASE.md). Do not reupload this mod to other sites.

## Compatibility notes

- Story Mode only
- One controller tool at a time
- One DualSense connection at a time: USB or Bluetooth, not both
- Other mods that replace `lml\stream\gamepad_icons_pc.ytd` will conflict; the installer backs that file up when it can
- Game updates can change icon files; run Install-DS5.bat or Install-DS4.bat again after a title update
- Native DualSense Support, DS4Windows, and Steam Input are independent solutions; install and update them from their own pages

## License

Copyright (c) 2026 DerDomml. All rights reserved except as granted in [LICENSE](LICENSE).

This is **not** an open-source license. You may use the mod for personal, non-profit play. You may not redistribute it, reupload it, sell it, or publish modified copies.

A public GitHub repository still allows other GitHub users to view and fork the repo **on GitHub** under GitHub's Terms of Service. That platform permission is not a license to redistribute the mod elsewhere. Uploading to Nexus Mods grants Nexus a license to host and deliver that file.

See [NOTICE](NOTICE) for trademarks and third-party credits.
