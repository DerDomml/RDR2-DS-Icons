"""Draw original DualSense Create and Options glyphs.

These images are original artwork for this mod. They are not Sony marketing
art and they are not extracted from Red Dead Redemption 2.
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path


def _chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_png(path: Path, width: int, height: int, rgba: bytes) -> None:
    if len(rgba) != width * height * 4:
        raise ValueError("RGBA buffer size does not match image dimensions")
    raw = b"".join(b"\x00" + rgba[y * width * 4 : (y + 1) * width * 4] for y in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def _set_pixel(buf: bytearray, width: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x < 0 or y < 0 or x >= width:
        return
    height = len(buf) // (width * 4)
    if y >= height:
        return
    i = (y * width + x) * 4
    buf[i : i + 4] = bytes(color)


def _draw_round_rect(
    buf: bytearray,
    width: int,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    radius: int,
    thickness: int,
    color: tuple[int, int, int, int],
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = 0
            dy = 0
            if x < x0 + radius:
                dx = x0 + radius - x
            elif x > x1 - radius:
                dx = x - (x1 - radius)
            if y < y0 + radius:
                dy = y0 + radius - y
            elif y > y1 - radius:
                dy = y - (y1 - radius)
            dist = (dx * dx + dy * dy) ** 0.5
            inside_outer = dist <= radius if (dx and dy) else True
            inner_x0, inner_y0 = x0 + thickness, y0 + thickness
            inner_x1, inner_y1 = x1 - thickness, y1 - thickness
            inner_radius = max(radius - thickness, 0)
            idx = 0
            idy = 0
            if x < inner_x0 + inner_radius:
                idx = inner_x0 + inner_radius - x
            elif x > inner_x1 - inner_radius:
                idx = x - (inner_x1 - inner_radius)
            if y < inner_y0 + inner_radius:
                idy = inner_y0 + inner_radius - y
            elif y > inner_y1 - inner_radius:
                idy = y - (inner_y1 - inner_radius)
            inside_inner = (
                inner_x0 <= x <= inner_x1
                and inner_y0 <= y <= inner_y1
                and ((idx == 0 or idy == 0) or (idx * idx + idy * idy) ** 0.5 <= inner_radius)
            )
            if inside_outer and not inside_inner:
                _set_pixel(buf, width, x, y, color)


def render_create_rgba(size: int = 128) -> bytes:
    """Small button with a plus. Kept compact so it does not read as the touchpad."""
    buf = bytearray(size * size * 4)
    color = (242, 242, 242, 255)
    half_w = max(int(size * 0.16), 8)
    half_h = max(int(size * 0.18), 9)
    cx, cy = size // 2, size // 2
    thickness = max(size // 18, 3)
    radius = max(size // 14, 5)
    _draw_round_rect(
        buf,
        size,
        cx - half_w,
        cy - half_h,
        cx + half_w,
        cy + half_h,
        radius,
        thickness,
        color,
    )
    arm = max(size // 10, 4)
    half = max(thickness // 2, 2)
    for y in range(cy - arm, cy + arm + 1):
        for x in range(cx - half, cx + half + 1):
            _set_pixel(buf, size, x, y, color)
    for y in range(cy - half, cy + half + 1):
        for x in range(cx - arm, cx + arm + 1):
            _set_pixel(buf, size, x, y, color)
    return bytes(buf)


def render_options_rgba(size: int = 128) -> bytes:
    """Three bars inside a circle, for the Options / pause prompt."""
    buf = bytearray(size * size * 4)
    color = (242, 242, 242, 255)
    cx = cy = size // 2
    radius = int(size * 0.34)
    thickness = max(size // 18, 3)
    outer = radius * radius
    inner = max(radius - thickness, 1) ** 2
    for y in range(size):
        for x in range(size):
            dist = (x - cx) * (x - cx) + (y - cy) * (y - cy)
            if inner <= dist <= outer:
                _set_pixel(buf, size, x, y, color)
    bar_w = int(size * 0.28)
    bar_h = max(size // 18, 3)
    gap = int(size * 0.10)
    for index in (-1, 0, 1):
        y0 = cy + index * gap - bar_h // 2
        for y in range(y0, y0 + bar_h):
            for x in range(cx - bar_w // 2, cx + bar_w // 2):
                _set_pixel(buf, size, x, y, color)
    return bytes(buf)


def write_create_png(path: Path, size: int = 128) -> Path:
    write_png(path, size, size, render_create_rgba(size))
    return path


def write_create_dds(path: Path, size: int = 64, template: bytes | None = None) -> Path:
    from dds_bc3 import write_dxt5_dds

    write_dxt5_dds(path, size, size, render_create_rgba(size), template=template)
    return path


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "work" / "create.png"
    write_create_png(out)
    print(out)
