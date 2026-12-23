# RDR2 DualSense / DualShock Symbols

Replace Red Dead Redemption 2's Xbox button prompts with DualSense symbols, or choose the optional DualShock 4 pack. This mod changes on-screen symbols only; a separate controller helper makes your controller work in the game.

## Before you start

- Windows 10 or 11 (64-bit) and a legally owned PC copy of Red Dead Redemption 2.
- **Choose one controller helper; do not combine multiple input tools:**
  - **Recommended for DualSense features:** [Native DualSense Support](https://www.nexusmods.com/reddeadredemption2/mods/11482) — per-weapon trigger feedback, health and wanted-status light-bar/LED feedback, and configurable in-game settings. I find it best to disable the cold shiver and footstep effects in the mod's **F8** menu.
  - **Alternative:** [DualSense 5 - Adaptive Triggers](https://www.nexusmods.com/reddeadredemption2/mods/1204) — adaptive trigger effects respond to your equipped weapon and its condition. [GitHub source](https://github.com/Shtivi/RDR2-DualSense).
  - **Alternative (requires paid DSX):** [RDR2 - DSX](https://www.nexusmods.com/reddeadredemption2/mods/2187) by Shtivi — weapon-specific adaptive trigger modes and RGB indicators for health, stamina, and Dead Eye. It requires the paid [DSX](https://store.steampowered.com/app/1812620/DSX/) program running in the background.
  - [DS4Windows](https://ds4-windows.com/) — virtual Xbox controller and basic rumble.
  - [Steam Input]([https://store.steampowered.com/controller/](https://partner.steamgames.com/doc/features/steam_controller/getting_started_for_players)) — if you launch the game through Steam.
- [Lenny's Mod Loader](https://www.rdr2mods.com/downloads/rdr2/tools/76-lennys-mod-loader-rdr/) and an ASI loader (`dinput8.dll`). The [ScriptHookRDR2 download](https://www.dev-c.com/rdr2/scripthookrdr2/) includes `dinput8.dll`; Native DualSense Support may already install it as part of its setup.
- [Python 3.10 or newer](https://www.python.org/downloads/) and [OpenRAGE](https://github.com/Two-Play/openRAGE/releases). These are used to build the icon file from your own game; the installer handles OpenRAGE's one-time [RDR2 key setup](https://openrage.dev/rdr2/).

## Install from a vanilla game

1. **Install one controller helper** from the choices above and follow its instructions. Do not run multiple helpers for the same controller. Connect the controller by USB **or** Bluetooth, not both.
2. **Install [Lenny's Mod Loader](https://www.rdr2mods.com/downloads/rdr2/tools/76-lennys-mod-loader-rdr/).** Follow its instructions and make sure its `vfs.asi` and `lml` folder are in the game folder beside `RDR2.exe`.
3. **Check for `dinput8.dll`** in that same game folder. If it is missing, install [ScriptHookRDR2](https://www.dev-c.com/rdr2/scripthookrdr2/) and copy `dinput8.dll` from its archive beside `RDR2.exe`. If your controller helper already installed it, skip this.
4. **Download and extract this mod** from the [latest release](https://github.com/DerDomml/RDR2-DS5-Symbols/releases/latest) to a normal folder such as Downloads. Do not extract it into the game folder. Install Python and tick **Add python.exe to PATH** during setup.
5. **Download and extract OpenRAGE.** Download the Windows release of [OpenRAGE](https://github.com/Two-Play/openRAGE/releases). Extract the OpenRAGE ZIP, then move its `openrage-...` folder into the extracted mod folder, beside `Install-DS5.bat`. Keep all the OpenRAGE files together, including `openrage.exe` and the `plugins` folder. The result should look like this:

   ```text
   mod folder\
     Install-DS5.bat
     openrage-v0.9.0-windows-x86_64\
       openrage.exe
       plugins\
       ... other OpenRAGE files ...
   ```

   The folder name may differ depending on the OpenRAGE version. Do not leave the files inside the ZIP. Before running the installer in step 6, start RDR2 in offline Story Mode. If RDR2 keys are missing, the installer will guide you through the one-time setup and ask before creating a temporary full-memory dump. The dump can contain login data, is passed only to OpenRAGE on your PC, and is deleted afterward. OpenRAGE keeps its `rdr2.keys` file for future installs. See the [RDR2 key setup details](https://openrage.dev/rdr2/).
6. Double-click **Install-DS5.bat** for DualSense symbols, or **Install-DS4.bat** for DualShock 4 symbols. Approve the Windows permission prompt if shown, then wait for the installer to confirm success. The first install builds the icon file from your game.
7. Return to **Story Mode** and press a controller button. Keyboard prompts may show until the game detects controller input.

The game folder should now contain `RDR2.exe`, `dinput8.dll`, `vfs.asi`, and `lml`. The installer copies the generated icon file to `lml\stream` and backs up an existing `gamepad_icons_pc.ytd` there.

## Switch or uninstall

- Switch symbol packs any time by running the other installer: **Install-DS5.bat** or **Install-DS4.bat**.
- To remove this mod, run **Uninstall.bat**. It removes this mod's files and restores a backed-up icon file if one existed. It does not remove Lenny's Mod Loader, ScriptHook, or other mods.
- After a game update, run the installer again to rebuild the icons from the updated game.

## Troubleshooting

- **Python not found:** reinstall Python and enable **Add python.exe to PATH**.
- **OpenRAGE not found:** check that the extracted `openrage-...` folder is beside `Install-DS5.bat` and contains `openrage.exe`, not just the ZIP. Keep the extracted files together.
- **OpenRAGE cannot read the game archives:** complete its [RDR2 key setup](https://openrage.dev/rdr2/) and run the installer again.
- **Xbox prompts remain:** make sure your single chosen controller helper is configured and running, then press a controller button in Story Mode.
- **The controller works in Windows but not in-game:** use only one connection (USB or Bluetooth). If using a DualSense helper or DS4Windows, disable Steam Input for RDR2; if using Steam Input, enable it for the game.
- **Other icon mods:** mods that replace `lml\stream\gamepad_icons_pc.ytd` conflict with this one.

## Important

Use this mod in **offline Story Mode only**. Remove or disable it before going online. This unofficial community project is not affiliated with Rockstar Games, and it does not include game files or Rockstar icon assets; generated files stay on your PC. See [LICENSE](LICENSE) and [NOTICE](NOTICE) for terms and credits.

For release packaging notes, see [docs/RELEASE.md](docs/RELEASE.md).
