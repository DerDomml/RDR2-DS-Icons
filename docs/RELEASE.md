# Release packaging

This document is for the author. Players should follow the root README.

Do not publish a release until you decide to upload it. This repository's
scripts only prepare local files.

## What a release may contain

Allowed:

- README, LICENSE, NOTICE
- Install-DS5.bat, Install-DS4.bat, Configure.bat, Uninstall.bat
- symbols.ini
- Build and install scripts
- Original Create and Options glyph art from this project
- Instructions that tell the player to build replacements from their own game

Do **not** bundle:

- ScriptHookRDR2 (`ScriptHookRDR2.dll`, `dinput8.dll`)
- Lenny's Mod Loader
- ViGEmBus
- DualSense 5 - Adaptive Triggers
- Native DualSense Support
- RDR2 - DSX or the DSX application
- DS4Windows
- Python or OpenRAGE
- Rockstar `.rpf`, `.ytd`, or `.gfx` files extracted from the game

Nexus Mods prohibits copyrighted game content unless the rights holder has
granted permission. The safe public package is the source plus install scripts.
A player then runs Install-DS5.bat or Install-DS4.bat, which builds icon files
from their own install.

Do not ship LML `install.xml` FileReplacement packages as the player install
method. That path crashed Story Mode in testing. The working method is
`lml/stream/gamepad_icons_pc.ytd`.

## Build the zip

```powershell
python tools/pack_release.py
```

Output: `dist/RDR2-DS5-Symbols-<version>.zip`

The zip layout is:

```
RDR2-DS5-Symbols-<version>/
  README.txt
  LICENSE
  NOTICE
  Install-DS5.bat
  Install-DS4.bat
  Configure.bat
  Uninstall.bat
  symbols.ini
  tools/
  assets/
  lml/
```

`README.txt` is a copy of the root README for Nexus users who open the archive
without GitHub.

## GitHub Releases

1. Confirm `LICENSE`, `README.md`, and `NOTICE` are current.
2. Run `python tools/pack_release.py`.
3. Create a GitHub Release from `main`.
4. Attach the zip from `dist/`.
5. In the release notes, repeat that players must own RDR2, install
   Lenny's Mod Loader and an ASI loader themselves, choose one controller
   helper (preferably DualSense 5 - Adaptive Triggers, or Native DualSense
   Support, RDR2 - DSX, DS4Windows, or Steam Input), connect the DualSense
   by USB or Bluetooth but not both, and build icon files from their own game.
   RDR2 - DSX requires the paid DSX program and should credit Shtivi.
6. Do not mark the project as GPL or another open-source license.

## Nexus Mods

1. Create a new Red Dead Redemption 2 mod page.
2. Use the same description as the README summary: symbols only; preferred
   DualSense features come from DualSense 5 - Adaptive Triggers, with Native
   DualSense Support and RDR2 - DSX as alternatives. RDR2 - DSX requires the
   paid DSX program and should credit Shtivi; DS4Windows and Steam Input are
   also options for conventional controller support.
   Tell players to connect the DualSense by USB or Bluetooth, not both at
   once. USB is the more reliable path. If the virtual Xbox 360 controller
   appears and the game does not respond, disconnect one path and restart
   Story Mode.
3. Set requirements:
   - Lenny's Mod Loader (off-site)
   - An ASI loader / `dinput8.dll` (off-site; included with Script Hook RDR2)
   - One controller helper: DualSense 5 - Adaptive Triggers (preferred),
     Native DualSense Support, RDR2 - DSX (requires the paid DSX program),
     DS4Windows, or Steam Input
   - Python 3.10+ and OpenRAGE for the local build
4. Upload the zip from `dist/` as the main file.
5. Permissions should match [LICENSE](../LICENSE):
   - Upload / redistribution: not allowed
   - Modification: personal use only, no redistribution of modified files
   - Conversion to other games: not allowed
   - Asset use: not allowed without permission
   - Commercial use / donation points from this file: not allowed
6. Credits: Rockstar Games for the original icon files that players extract
   themselves; Lenny's Mod Loader as a requirement, not a bundled file.
7. After the page is live, put the Nexus URL in the root README.

## Versioning

`tools/pack_release.py` reads `VERSION`. Bump that file before packing a new
release.
