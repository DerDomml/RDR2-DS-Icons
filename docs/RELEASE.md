# Release packaging

This document is for the author. Players should follow the root README.

Do not publish a release until you decide to upload it. This repository's
scripts only prepare local files.

## What a release may contain

Allowed:

- README, LICENSE, NOTICE
- LML `install.xml` files
- Build scripts
- Original Create glyph art from this project
- Instructions that tell the player to build replacements from their own game

Do **not** bundle:

- ScriptHookRDR2 (`ScriptHookRDR2.dll`, `dinput8.dll`)
- Lenny's Mod Loader
- ViGEmBus
- Native DualSense Support
- DS4Windows
- Rockstar `.rpf`, `.ytd`, or `.gfx` files extracted from the game

Nexus Mods prohibits copyrighted game content unless the rights holder has
granted permission. The safe public package is the source plus build scripts.
A player then runs `python tools/build_symbols.py` against their own install.

## Build the zip

```powershell
python tools/pack_release.py
```

Output: `dist/RDR2-DS5-Symbols-<version>.zip`

The zip layout is:

```
RDR2-DS5-Symbols/
  README.txt
  LICENSE
  NOTICE
  tools/
  assets/
  lml/
    RDR2-DS5-Symbols/install.xml
    RDR2-DS4-Symbols/install.xml
```

`README.txt` is a copy of the root README for Nexus users who open the archive
without GitHub.

## GitHub Releases

1. Confirm `LICENSE`, `README.md`, and `NOTICE` are current.
2. Run `python tools/pack_release.py`.
3. Create a GitHub Release from `main`.
4. Attach the zip from `dist/`.
5. In the release notes, repeat that players must own RDR2, install
   ScriptHookRDR2 and Lenny's Mod Loader themselves, and build icon files
   from their own game.
6. Do not mark the project as GPL or another open-source license.

## Nexus Mods

1. Create a new Red Dead Redemption 2 mod page.
2. Use the same description as the README summary: symbols only; companion
   functionality comes from Native DualSense Support or DS4Windows.
3. Set requirements:
   - Script Hook RDR2 (off-site)
   - Lenny's Mod Loader (off-site)
   - Native DualSense Support **or** DS4Windows
4. Upload the zip from `dist/` as the main file.
5. Permissions should match [LICENSE](../LICENSE):
   - Upload / redistribution: not allowed
   - Modification: personal use only, no redistribution of modified files
   - Conversion to other games: not allowed
   - Asset use: not allowed without permission
   - Commercial use / donation points from this file: not allowed
6. Credits: Rockstar Games for the original icon files that players extract
   themselves; ScriptHookRDR2 and Lenny's Mod Loader as requirements, not
   bundled files.
7. After the page is live, put the Nexus URL in the root README.

## Versioning

`tools/pack_release.py` reads `VERSION`. Bump that file before packing a new
release.
