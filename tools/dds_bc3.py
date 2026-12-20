"""Encode and replace 64x64 DXT5/BC3 textures used by RDR2 icon dictionaries."""

from __future__ import annotations

import struct
from pathlib import Path

DDS_HEADER_SIZE = 128
BC3_PAYLOAD_SIZE = 4096
ICON_SIZE = 64


def _rgb565(r: int, g: int, b: int) -> int:
    return ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)


def _from_565(value: int) -> tuple[int, int, int]:
    r = ((value >> 11) & 31) * 255 // 31
    g = ((value >> 5) & 63) * 255 // 63
    b = (value & 31) * 255 // 31
    return r, g, b


def _dist(a: tuple[int, int, int], b: tuple[int, int, int]) -> int:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def _encode_alpha_block(alphas: list[int]) -> bytes:
    a0 = max(alphas)
    a1 = min(alphas)
    if a0 == a1:
        return bytes([a0, a1]) + b"\x00" * 6
    if a0 < a1:
        a0, a1 = a1, a0
    palette = [a0, a1] + [((7 - i) * a0 + i * a1) // 7 for i in range(1, 7)]
    bits = 0
    for i, alpha in enumerate(alphas):
        best = min(range(8), key=lambda idx: abs(palette[idx] - alpha))
        bits |= best << (3 * i)
    return bytes([a0, a1]) + bits.to_bytes(6, "little")


def _encode_color_block(pixels: list[tuple[int, int, int, int]]) -> bytes:
    opaque = [(p[0], p[1], p[2]) for p in pixels if p[3] > 0]
    if not opaque:
        return b"\x00" * 8
    # Use luminance extremes so a white glyph on black stays crisp.
    c0_rgb = max(opaque, key=lambda c: c[0] + c[1] + c[2])
    c1_rgb = min(opaque, key=lambda c: c[0] + c[1] + c[2])
    c0 = _rgb565(*c0_rgb)
    c1 = _rgb565(*c1_rgb)
    if c0 == c1:
        c1 = 0 if c0 else 0xFFFF
    if c0 < c1:
        c0, c1 = c1, c0
        c0_rgb, c1_rgb = c1_rgb, c0_rgb
    p0 = _from_565(c0)
    p1 = _from_565(c1)
    palette = [
        p0,
        p1,
        ((2 * p0[0] + p1[0]) // 3, (2 * p0[1] + p1[1]) // 3, (2 * p0[2] + p1[2]) // 3),
        ((p0[0] + 2 * p1[0]) // 3, (p0[1] + 2 * p1[1]) // 3, (p0[2] + 2 * p1[2]) // 3),
    ]
    bits = 0
    for i, pixel in enumerate(pixels):
        rgb = (pixel[0], pixel[1], pixel[2])
        best = min(range(4), key=lambda idx: _dist(palette[idx], rgb))
        bits |= best << (2 * i)
    return struct.pack("<HHI", c0, c1, bits)


def encode_bc3(width: int, height: int, rgba: bytes) -> bytes:
    if width % 4 or height % 4:
        raise ValueError("BC3 textures must be multiples of 4 pixels")
    if len(rgba) != width * height * 4:
        raise ValueError("RGBA buffer size does not match image dimensions")
    out = bytearray()
    for by in range(0, height, 4):
        for bx in range(0, width, 4):
            pixels = []
            for y in range(4):
                for x in range(4):
                    i = ((by + y) * width + (bx + x)) * 4
                    pixels.append((rgba[i], rgba[i + 1], rgba[i + 2], rgba[i + 3]))
            out += _encode_alpha_block([p[3] for p in pixels])
            out += _encode_color_block(pixels)
    return bytes(out)


def decode_bc3(width: int, height: int, payload: bytes) -> bytes:
    rgba = bytearray(width * height * 4)
    offset = 0
    for by in range(0, height, 4):
        for bx in range(0, width, 4):
            block = payload[offset : offset + 16]
            offset += 16
            a0, a1 = block[0], block[1]
            abits = int.from_bytes(block[2:8], "little")
            if a0 > a1:
                apal = [a0, a1] + [((7 - i) * a0 + i * a1) // 7 for i in range(1, 7)]
            else:
                apal = [a0, a1] + [((5 - i) * a0 + i * a1) // 5 for i in range(1, 5)] + [0, 255]
            c0, c1, cbits = struct.unpack_from("<HHI", block, 8)
            p0 = _from_565(c0)
            p1 = _from_565(c1)
            if c0 > c1:
                cpal = [
                    p0,
                    p1,
                    ((2 * p0[0] + p1[0]) // 3, (2 * p0[1] + p1[1]) // 3, (2 * p0[2] + p1[2]) // 3),
                    ((p0[0] + 2 * p1[0]) // 3, (p0[1] + 2 * p1[1]) // 3, (p0[2] + 2 * p1[2]) // 3),
                ]
            else:
                cpal = [
                    p0,
                    p1,
                    ((p0[0] + p1[0]) // 2, (p0[1] + p1[1]) // 2, (p0[2] + p1[2]) // 2),
                    (0, 0, 0),
                ]
            for i in range(16):
                x = bx + (i % 4)
                y = by + (i // 4)
                alpha = apal[(abits >> (3 * i)) & 7]
                color = cpal[(cbits >> (2 * i)) & 3]
                o = (y * width + x) * 4
                rgba[o : o + 4] = bytes((color[0], color[1], color[2], alpha))
    return bytes(rgba)


def write_dxt5_dds(path: Path, width: int, height: int, rgba: bytes, template: bytes | None = None) -> Path:
    payload = encode_bc3(width, height, rgba)
    if template and len(template) >= DDS_HEADER_SIZE:
        header = bytearray(template[:DDS_HEADER_SIZE])
    else:
        header = bytearray(DDS_HEADER_SIZE)
        header[0:4] = b"DDS "
        struct.pack_into("<I", header, 4, 124)
        struct.pack_into("<I", header, 8, 0x000A1007)
        struct.pack_into("<I", header, 12, height)
        struct.pack_into("<I", header, 16, width)
        struct.pack_into("<I", header, 20, len(payload))
        struct.pack_into("<I", header, 28, 1)
        struct.pack_into("<I", header, 76, 32)
        struct.pack_into("<I", header, 80, 0x4)
        header[84:88] = b"DXT5"
        struct.pack_into("<I", header, 108, 0x1000)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes(header) + payload)
    return path


def dds_payload(path: Path) -> bytes:
    data = path.read_bytes()
    if data[:4] != b"DDS ":
        raise ValueError(f"{path} is not a DDS file")
    fourcc = data[84:88]
    if fourcc != b"DXT5":
        raise ValueError(f"{path} is {fourcc!r}, expected DXT5")
    payload = data[DDS_HEADER_SIZE:]
    if len(payload) != BC3_PAYLOAD_SIZE:
        raise ValueError(f"{path} payload is {len(payload)} bytes, expected {BC3_PAYLOAD_SIZE}")
    return payload


def is_icon_dxt5(path: Path) -> bool:
    data = path.read_bytes()
    return (
        data[:4] == b"DDS "
        and data[84:88] == b"DXT5"
        and len(data) == DDS_HEADER_SIZE + BC3_PAYLOAD_SIZE
    )


def replace_ytd_texture(ytd_path: Path, original_dds: Path, new_dds: Path) -> None:
    ytd = bytearray(ytd_path.read_bytes())
    old = dds_payload(original_dds)
    new = dds_payload(new_dds)
    matches = []
    start = 0
    while True:
        idx = ytd.find(old, start)
        if idx < 0:
            break
        matches.append(idx)
        start = idx + 1
    if not matches:
        raise ValueError(f"could not find {original_dds.name} payload in {ytd_path.name}")
    for idx in matches:
        ytd[idx : idx + len(old)] = new
    ytd_path.write_bytes(ytd)
