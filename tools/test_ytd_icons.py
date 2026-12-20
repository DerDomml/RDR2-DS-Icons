#!/usr/bin/env python3
"""Self-test for loose YTD icon parsing and PlayStation swaps."""

from __future__ import annotations

import tempfile
from pathlib import Path

from ytd_icons import (
    apply_system_button_icons,
    load_ytd,
    replace_icon_payload,
    swap_playstation_icons,
    texture_map,
    texture_payload,
    write_synthetic_ytd,
)


def payload(fill: int) -> bytes:
    return bytes([fill]) * 4096


def placeholder() -> bytes:
    return b"\x00" * 8


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "icons.ytd"
        write_synthetic_ytd(
            path,
            [
                ("button_30_img", payload(0x11), 64, 64, 77),
                ("ps4_button_30_img", payload(0x22), 64, 64, 77),
                ("button_38_img", payload(0x33), 64, 64, 77),
                ("ps4_button_38_img", payload(0x44), 64, 64, 77),
                ("button_39_img", payload(0x77), 64, 64, 77),
                ("ps4_button_39_img", payload(0x88), 64, 64, 77),
                ("button_40_img", payload(0x11), 64, 64, 77),
                ("ps4_button_40_img", payload(0x66), 64, 64, 77),
                ("button_48_img", placeholder(), 4, 4, 71),
                ("ps4_button_48_img", placeholder(), 4, 4, 71),
            ],
        )
        raw, textures = load_ytd(path)
        names = texture_map(textures)
        assert names["button_30_img"].is_icon_bc3
        assert not names["button_48_img"].is_icon_bc3
        assert texture_payload(raw, names["button_30_img"]) == payload(0x11)

        swapped = swap_playstation_icons(path)
        assert swapped == 4, swapped
        raw, textures = load_ytd(path)
        names = texture_map(textures)
        assert texture_payload(raw, names["button_30_img"]) == payload(0x22)
        assert texture_payload(raw, names["ps4_button_30_img"]) == payload(0x22)
        assert texture_payload(raw, names["button_38_img"]) == payload(0x44)
        assert texture_payload(raw, names["button_39_img"]) == payload(0x88)

        apply_system_button_icons(path, payload(0x99), payload(0xAA))
        raw, textures = load_ytd(path)
        names = texture_map(textures)
        assert texture_payload(raw, names["button_38_img"]) == payload(0x99)
        assert texture_payload(raw, names["button_39_img"]) == payload(0xAA)
        assert texture_payload(raw, names["ps4_button_39_img"]) == payload(0x88)

        apply_system_button_icons(path, payload(0x99))
        raw, textures = load_ytd(path)
        names = texture_map(textures)
        assert texture_payload(raw, names["button_38_img"]) == payload(0x99)
        assert texture_payload(raw, names["button_39_img"]) == payload(0x44)
        # button_40_img started with the same payload as button_30_img. A named
        # replace must not copy PlayStation art onto that unrelated slot.
        assert texture_payload(raw, names["button_40_img"]) == payload(0x66)
        assert texture_payload(raw, names["button_48_img"]) == placeholder()

        replace_icon_payload(path, "button_38_img", payload(0x55))
        raw, textures = load_ytd(path)
        names = texture_map(textures)
        assert texture_payload(raw, names["button_38_img"]) == payload(0x55)
        print("ytd icon self-test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
