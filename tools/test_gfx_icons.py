#!/usr/bin/env python3
"""Self-test for the GFX icon patcher using a synthetic movie."""

from __future__ import annotations

import struct
import tempfile
from pathlib import Path

from gfx_icons import (
    CREATE_IMAGE_NAME,
    list_external_images,
    load_gfx,
    patch_file,
    read_tags,
)


def encode_image(char_id: int, name: str, file_name: str) -> bytes:
    name_b = name.encode("latin-1")
    file_b = file_name.encode("latin-1")
    return (
        struct.pack("<HHHHH", char_id, 0, 1, 64, 64)
        + bytes([len(name_b)])
        + name_b
        + bytes([len(file_b)])
        + file_b
        + b"\x00"
    )


def encode_tag(code: int, body: bytes) -> bytes:
    if len(body) >= 63:
        return struct.pack("<HI", (code << 6) | 63, len(body)) + body
    return struct.pack("<H", (code << 6) | len(body)) + body


def make_synthetic_gfx_with_share_name() -> bytes:
    header = bytearray(b"GFX" + bytes([10]) + b"\x00\x00\x00\x00" + bytes([8, 0]))
    header += struct.pack("<HH", 0x1E00, 1)
    tags = b"".join(
        [
            encode_tag(1009, encode_image(1, "button_30_img", "button_30")),
            encode_tag(1009, encode_image(2, "ps4_button_30_img", "share")),
            encode_tag(0, b""),
        ]
    )
    data = bytearray(header + tags)
    struct.pack_into("<I", data, 4, len(data))
    return bytes(data)


def make_synthetic_gfx() -> bytes:
    # RECT starts at offset 8. nbits=1 makes the RECT 2 bytes, then 4 bytes of
    # frame rate and frame count, so tags start at offset 14.
    header = bytearray(b"GFX" + bytes([10]) + b"\x00\x00\x00\x00" + bytes([8, 0]))
    header += struct.pack("<HH", 0x1E00, 1)
    tags = b"".join(
        [
            encode_tag(1009, encode_image(1, "button_30_img", "button_30")),
            encode_tag(1009, encode_image(2, "ps4_button_30_img", "ps4_share_img")),
            encode_tag(1009, encode_image(3, "button_31_img", "button_31")),
            encode_tag(1009, encode_image(4, "ps4_button_31_img", "ps4_options")),
            encode_tag(0, b""),
        ]
    )
    data = header + tags
    data = bytearray(data)
    struct.pack_into("<I", data, 4, len(data))
    return bytes(data)


def main() -> int:
    raw = make_synthetic_gfx()
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.gfx"
        ds4 = Path(tmp) / "ds4.gfx"
        ds5 = Path(tmp) / "ds5.gfx"
        src.write_bytes(raw)
        loaded = load_gfx(src)
        names = list_external_images(loaded)
        assert names == [
            "button_30_img",
            "ps4_button_30_img",
            "button_31_img",
            "ps4_button_31_img",
        ], names

        info4 = patch_file(src, ds4, use_create=False)
        assert info4["pairs"] == 2
        patched_names = list_external_images(ds4.read_bytes())
        assert patched_names.count("ps4_button_30_img") == 2
        assert "button_30_img" not in patched_names

        # Share detection uses the copied PlayStation name. Give the synthetic
        # Share slot a name that contains "share" so the DualSense pack can
        # retarget it.
        share_raw = make_synthetic_gfx_with_share_name()
        src.write_bytes(share_raw)
        info5 = patch_file(src, ds5, use_create=True)
        assert info5["create_applied"] is True
        ds5_names = list_external_images(ds5.read_bytes())
        assert CREATE_IMAGE_NAME in ds5_names

        # Character IDs of the Xbox slots must stay in place.
        _, tags = read_tags(ds4.read_bytes())
        xbox_ids = [struct.unpack_from("<H", body)[0] for code, body, _ in tags if code == 1009][:1]
        assert xbox_ids == [1]
        print("gfx patcher self-test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
