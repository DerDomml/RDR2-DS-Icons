RDR2 DualShock 4 Symbols (optional pack)

Copy this folder to:
  <RDR2>\lml\RDR2-DS4-Symbols

The data\ folder must contain files built from your own game:
  gamepad_icons_pc.ytd
  pm_settings_controls.ytd   (optional, pause-menu controller diagram)

Build them with:
  python tools/build_symbols.py --game "<path to Red Dead Redemption 2>"

Enable the pack in Lenny's Mod Loader. If lml\mods.xml exists, this folder
must be listed with Enabled true.

This pack keeps the Share glyph. Install only one prompt pack at a time.
Do not also install RDR2-DS5-Symbols.
