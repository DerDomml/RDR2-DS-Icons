#!/usr/bin/env python3
"""Self-test for loose YTD icon parsing and PlayStation swaps."""

from __future__ import annotations

import tempfile
from pathlib import Path

from create_glyph import render_create_rgba, render_options_rgba
from dds_bc3 import decode_bc3, encode_bc3
from ytd_icons import (
    apply_system_button_icons,
    load_ytd,
    replace_icon_payload,
    swap_playstation_icons,
    system_button_icons_match,
    texture_map,
    texture_payload,
    write_synthetic_ytd,
)


def payload(fill: int) -> bytes:
    return bytes([fill]) * 4096


def placeholder() -> bytes:
    return b"\x00" * 8


def visible_bounds(rgba: bytes) -> tuple[int, int, int, int]:
    pixels = [(i % 64, i // 64) for i in range(64 * 64) if rgba[4 * i + 3] >= 128]
    return (
        min(x for x, _ in pixels),
        min(y for _, y in pixels),
        max(x for x, _ in pixels),
        max(y for _, y in pixels),
    )


def main() -> int:
    for render, min_width, min_height in (
        (render_create_rgba, 39, 47),
        (render_options_rgba, 53, 53),
    ):
        rgba = decode_bc3(64, 64, encode_bc3(64, 64, render(64)))
        x0, y0, x1, y1 = visible_bounds(rgba)
        assert x1 - x0 + 1 >= min_width and y1 - y0 + 1 >= min_height
        assert 0 < x0 <= x1 < 63 and 0 < y0 <= y1 < 63

    create = decode_bc3(64, 64, encode_bc3(64, 64, render_create_rgba(64)))
    for x, y in ((14, 26), (18, 18), (24, 12)):
        assert create[4 * (y * 64 + x) + 3] == 255
    assert create[4 * (37 * 64 + 38) + 3] == 0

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

        apply_system_button_icons(path, payload(0x99), use_touchpad=True)
        raw, textures = load_ytd(path)
        names = texture_map(textures)
        assert texture_payload(raw, names["button_38_img"]) == payload(0x99)
        assert texture_payload(raw, names["button_39_img"]) == payload(0x88)
        assert texture_payload(raw, names["ps4_button_39_img"]) == payload(0x88)
        assert system_button_icons_match(path, payload(0x99), use_touchpad=True)
        assert not system_button_icons_match(path, payload(0x99), use_touchpad=False)
        assert not system_button_icons_match(path, payload(0xAA), use_touchpad=True)

        apply_system_button_icons(path, payload(0x99))
        raw, textures = load_ytd(path)
        names = texture_map(textures)
        assert texture_payload(raw, names["button_38_img"]) == payload(0x99)
        assert texture_payload(raw, names["button_39_img"]) == payload(0x44)
        assert system_button_icons_match(path, payload(0x99), use_touchpad=False)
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
