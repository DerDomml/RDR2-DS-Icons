"""Patch RDR2 gamepad_icons_pc.gfx so Xbox prompt slots draw PlayStation art.

The PC icon movie stores both sets: Xbox records named button_N_img and
PlayStation records named ps4_button_N_img. When RDR2 thinks an Xbox pad is
connected it draws the Xbox slots. This copies each PlayStation image record
into its Xbox twin while keeping the Xbox character ID.

The DualSense pack can also retarget the Share image name to a Create image
name after that copy.
"""

from __future__ import annotations

import re
import struct
import zlib
from pathlib import Path

EXT_IMAGE = 1009  # Scaleform DefineExternalImage2
BUTTON_RE = re.compile(r"^button_\d+_img$")
PS4_PREFIX = "ps4_"
CREATE_IMAGE_NAME = "ds5_create_img"
SHARE_IMAGE_NAME = "ps4_button_38_img"


class GfxError(RuntimeError):
    pass


def load_gfx(path: Path) -> bytes:
    data = path.read_bytes()
    if data[:3] == b"GFX":
        return data
    if data[:3] == b"CFX":
        try:
            inflated = zlib.decompress(data[8:])
        except zlib.error as exc:
            raise GfxError(f"{path} is a compressed CFX file that could not be inflated") from exc
        if inflated[:3] != b"GFX":
            raise GfxError(f"{path} inflated to something other than a GFX movie")
        return inflated
    raise GfxError(f"{path} is not an uncompressed GFX or compressed CFX Scaleform file")


def _header_end(data: bytes) -> int:
    if len(data) < 12:
        raise GfxError("GFX file is too small")
    nbits = data[8] >> 3
    rect_bytes = (5 + 4 * nbits + 7) // 8
    start = 8 + rect_bytes + 4  # RECT, frame rate, frame count
    if start > len(data):
        raise GfxError("GFX header is truncated")
    return start


def read_tags(data: bytes) -> tuple[bytes, list[list]]:
    start = _header_end(data)
    tags: list[list] = []
    pos = start
    while pos < len(data):
        if pos + 2 > len(data):
            raise GfxError("GFX tag header is truncated")
        header = struct.unpack_from("<H", data, pos)[0]
        code, length, pos = header >> 6, header & 63, pos + 2
        long_form = length == 63
        if long_form:
            if pos + 4 > len(data):
                raise GfxError("GFX long tag length is truncated")
            length = struct.unpack_from("<I", data, pos)[0]
            pos += 4
        body = data[pos : pos + length]
        if len(body) != length:
            raise GfxError("GFX tag body is truncated")
        tags.append([code, body, long_form])
        pos += length
        if code == 0:
            break
    return data[:start], tags


def write_tags(head: bytes, tags: list[list]) -> bytes:
    out = bytearray(head)
    for code, body, long_form in tags:
        if long_form or len(body) >= 63:
            out += struct.pack("<HI", (code << 6) | 63, len(body))
        else:
            out += struct.pack("<H", (code << 6) | len(body))
        out += body
    struct.pack_into("<I", out, 4, len(out))
    return bytes(out)


def image_name(body: bytes) -> str:
    if len(body) < 11:
        raise GfxError("DefineExternalImage2 record is too small")
    name_len = body[10]
    end = 11 + name_len
    if end > len(body):
        raise GfxError("DefineExternalImage2 name is truncated")
    return body[11:end].decode("latin-1")


def image_file_name(body: bytes) -> str:
    name = image_name(body)
    pos = 11 + len(name)
    if pos >= len(body):
        return ""
    file_len = body[pos]
    start = pos + 1
    end = start + file_len
    if end > len(body):
        return ""
    return body[start:end].decode("latin-1")


def set_image_name(body: bytes, new_name: str) -> bytes:
    old_name = image_name(body)
    encoded = new_name.encode("latin-1")
    if len(encoded) > 255:
        raise GfxError("image name is too long")
    rest_start = 11 + len(old_name)
    return body[:10] + bytes([len(encoded)]) + encoded + body[rest_start:]


def list_external_images(data: bytes) -> list[str]:
    _, tags = read_tags(data)
    return [image_name(body) for code, body, _ in tags if code == EXT_IMAGE]


def patch_playstation_slots(data: bytes) -> tuple[bytes, list[tuple[str, str]]]:
    if data[:3] != b"GFX":
        raise GfxError("patch_playstation_slots expects an uncompressed GFX movie")
    head, tags = read_tags(data)
    images = {image_name(tag[1]): tag for tag in tags if tag[0] == EXT_IMAGE}
    pairs: list[tuple[str, str]] = []
    for name in images:
        if not BUTTON_RE.fullmatch(name):
            continue
        twin = PS4_PREFIX + name
        if twin in images:
            pairs.append((name, twin))
    if not pairs:
        raise GfxError(
            "no Xbox/PlayStation icon pairs found. Export the newer "
            "gamepad_icons_pc.gfx from the update archive."
        )
    # Copy, do not swap: PlayStation slots keep their own images.
    for xbox_name, ps_name in pairs:
        xbox_tag = images[xbox_name]
        ps_tag = images[ps_name]
        xbox_tag[1] = xbox_tag[1][:2] + ps_tag[1][2:]
    return write_tags(head, tags), pairs


def find_share_image_name(data: bytes) -> str | None:
    names = set(list_external_images(data))
    if SHARE_IMAGE_NAME in names:
        return SHARE_IMAGE_NAME
    _, tags = read_tags(data)
    for code, body, _ in tags:
        if code != EXT_IMAGE:
            continue
        name = image_name(body)
        file_name = image_file_name(body)
        blob = f"{name} {file_name}".lower()
        if "share" in blob:
            return name
    return None


def retarget_named_image(data: bytes, current_name: str, new_name: str) -> bytes:
    head, tags = read_tags(data)
    changed = 0
    for tag in tags:
        if tag[0] == EXT_IMAGE and image_name(tag[1]) == current_name:
            tag[1] = set_image_name(tag[1], new_name)
            changed += 1
    if not changed:
        raise GfxError(f"could not find image named {current_name}")
    return write_tags(head, tags)


def patch_file(src: Path, dst: Path, use_create: bool = False) -> dict:
    original = load_gfx(src)
    patched, pairs = patch_playstation_slots(original)
    share_name = find_share_image_name(patched)
    create_applied = False
    if use_create and share_name:
        patched = retarget_named_image(patched, share_name, CREATE_IMAGE_NAME)
        create_applied = True
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(patched)
    return {
        "pairs": len(pairs),
        "share_name": share_name,
        "create_applied": create_applied,
        "bytes": len(patched),
        "images": list_external_images(patched),
    }
