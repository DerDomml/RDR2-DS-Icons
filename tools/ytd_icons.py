"""Read and rewrite icon textures inside a loose RDR2 .ytd dictionary.

Extracted gamepad_icons_pc.ytd files are RSC8 resources. After OpenRAGE writes
the loose file, the dictionary is uncompressed: texture names and BC3 pixel
payloads can be read in Python. OpenRAGE is still required to pull the YTD out
of the encrypted game archives.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass
from pathlib import Path

RSC8_MAGIC = b"RSC8"
RSC8_HEADER_SIZE = 16
VIRTUAL_BASE = 0x50000000
PHYSICAL_BASE = 0x60000000
DICT_HASHES_OFF = 0x20
DICT_TEXTURES_OFF = 0x30
TEX_BLOCK_COUNT_OFF = 0x08
TEX_BLOCK_SIZE_OFF = 0x0C
TEX_WIDTH_OFF = 0x18
TEX_HEIGHT_OFF = 0x1A
TEX_FORMAT_OFF = 0x1F
TEX_MIPS_OFF = 0x22
TEX_NAME_OFF = 0x28
TEX_PIXELS_OFF = 0x38
TEXTURE_STRUCT_SIZE = 0xB0
DXGI_BC3 = 77
ICON_SIZE = 64
ICON_BC3_BYTES = 4096


class YtdError(RuntimeError):
    pass


@dataclass(frozen=True)
class YtdTexture:
    name: str
    width: int
    height: int
    format: int
    mip_levels: int
    data_offset: int
    data_size: int

    @property
    def is_icon_bc3(self) -> bool:
        return (
            self.width == ICON_SIZE
            and self.height == ICON_SIZE
            and self.format == DXGI_BC3
            and self.mip_levels == 1
            and self.data_size == ICON_BC3_BYTES
        )


def _u16(data: bytes, offset: int) -> int:
    return struct.unpack_from("<H", data, offset)[0]


def _u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def _u64(data: bytes, offset: int) -> int:
    return struct.unpack_from("<Q", data, offset)[0]


def _ptr_offset(ptr: int) -> int:
    return ptr & 0x0FFFFFFF


def _ptr_segment(ptr: int) -> int:
    return (ptr >> 28) & 0xF


def _virtual_file_offset(ptr: int) -> int:
    if ptr == 0 or _ptr_segment(ptr) != 5:
        raise YtdError(f"expected a virtual pointer, got {ptr:#x}")
    return RSC8_HEADER_SIZE + _ptr_offset(ptr)


def _read_c_string(data: bytes, offset: int) -> str:
    end = data.find(b"\x00", offset)
    if end < 0:
        raise YtdError("texture name is not terminated")
    return data[offset:end].decode("latin-1")


def parse_ytd(data: bytes) -> tuple[int, list[YtdTexture]]:
    if data[:4] != RSC8_MAGIC:
        raise YtdError("file is not an RSC8 texture dictionary")
    if len(data) < RSC8_HEADER_SIZE + 0x40:
        raise YtdError("YTD file is truncated")
    version = data[4]
    if version != 2:
        raise YtdError(f"unsupported RSC8 texture dictionary version {version}")

    virt_size = _u32(data, 8)
    phys_size = _u32(data, 12) & ~0xF
    phys_base = RSC8_HEADER_SIZE + virt_size
    if virt_size < 0x40 or phys_base > len(data):
        raise YtdError(
            "YTD is not a loose extracted dictionary. Extract "
            "gamepad_icons_pc.ytd from your game with OpenRAGE first."
        )
    if phys_size and phys_base + phys_size > len(data) + 16:
        raise YtdError("YTD physical segment size does not match the file")

    tex_array = RSC8_HEADER_SIZE + DICT_TEXTURES_OFF
    tex_ptr = _u64(data, tex_array)
    tex_count = _u16(data, tex_array + 8)
    if tex_count == 0 or tex_count > 4096:
        raise YtdError("YTD texture count is invalid")
    list_off = _virtual_file_offset(tex_ptr)
    if list_off + tex_count * 8 > len(data):
        raise YtdError("YTD texture pointer list is truncated")

    textures: list[YtdTexture] = []
    for index in range(tex_count):
        item_ptr = _u64(data, list_off + index * 8)
        tex_off = _virtual_file_offset(item_ptr)
        if tex_off + TEXTURE_STRUCT_SIZE > len(data):
            raise YtdError("YTD texture header is truncated")
        name_ptr = _u64(data, tex_off + TEX_NAME_OFF)
        pixel_ptr = _u64(data, tex_off + TEX_PIXELS_OFF)
        if _ptr_segment(pixel_ptr) != 6:
            raise YtdError("YTD texture pixels are not in the physical segment")
        name = _read_c_string(data, _virtual_file_offset(name_ptr))
        block_count = _u32(data, tex_off + TEX_BLOCK_COUNT_OFF)
        block_size = _u32(data, tex_off + TEX_BLOCK_SIZE_OFF)
        data_size = block_count * block_size
        data_offset = phys_base + _ptr_offset(pixel_ptr)
        if data_size <= 0 or data_offset + data_size > len(data):
            raise YtdError(f"texture {name} pixel payload is truncated")
        textures.append(
            YtdTexture(
                name=name,
                width=_u16(data, tex_off + TEX_WIDTH_OFF),
                height=_u16(data, tex_off + TEX_HEIGHT_OFF),
                format=data[tex_off + TEX_FORMAT_OFF],
                mip_levels=data[tex_off + TEX_MIPS_OFF],
                data_offset=data_offset,
                data_size=data_size,
            )
        )
    return phys_base, textures


def load_ytd(path: Path) -> tuple[bytes, list[YtdTexture]]:
    data = path.read_bytes()
    _, textures = parse_ytd(data)
    return data, textures


def texture_map(textures: list[YtdTexture]) -> dict[str, YtdTexture]:
    return {texture.name: texture for texture in textures}


def texture_payload(data: bytes, texture: YtdTexture) -> bytes:
    return data[texture.data_offset : texture.data_offset + texture.data_size]


def replace_named_payload(data: bytearray, texture: YtdTexture, payload: bytes) -> None:
    if len(payload) != texture.data_size:
        raise YtdError(
            f"{texture.name} payload is {len(payload)} bytes, expected {texture.data_size}"
        )
    data[texture.data_offset : texture.data_offset + texture.data_size] = payload


def swap_playstation_icons(ytd_path: Path) -> int:
    raw, textures = load_ytd(ytd_path)
    by_name = texture_map(textures)
    data = bytearray(raw)
    swapped = 0
    for texture in textures:
        if not texture.name.startswith("button_") or not texture.name.endswith("_img"):
            continue
        twin = by_name.get("ps4_" + texture.name)
        if twin is None:
            continue
        if not texture.is_icon_bc3 or not twin.is_icon_bc3:
            continue
        replace_named_payload(data, texture, texture_payload(raw, twin))
        swapped += 1
    if not swapped:
        raise YtdError(f"no Xbox/PlayStation icon pairs found in {ytd_path.name}")
    ytd_path.write_bytes(data)
    return swapped


MENU_SLOT = "button_38_img"
VIEW_SLOT = "button_39_img"
SHARE_SLOT = "ps4_button_38_img"
TOUCHPAD_SLOT = "ps4_button_39_img"


def apply_system_button_icons(
    ytd_path: Path,
    options_payload: bytes,
    use_touchpad: bool = False,
) -> None:
    """Put Options on pause and the selected PlayStation glyph on Toggle View."""
    raw, textures = load_ytd(ytd_path)
    names = texture_map(textures)
    source_slot = TOUCHPAD_SLOT if use_touchpad else SHARE_SLOT
    for name in (MENU_SLOT, VIEW_SLOT, source_slot):
        texture = names.get(name)
        if texture is None or not texture.is_icon_bc3:
            raise YtdError(f"{ytd_path.name} is missing a usable {name} texture")
    data = bytearray(raw)
    replace_named_payload(data, names[MENU_SLOT], options_payload)
    replace_named_payload(data, names[VIEW_SLOT], texture_payload(raw, names[source_slot]))
    ytd_path.write_bytes(data)


def system_button_icons_match(ytd_path: Path, options_payload: bytes, use_touchpad: bool) -> bool:
    raw, textures = load_ytd(ytd_path)
    names = texture_map(textures)
    source_slot = TOUCHPAD_SLOT if use_touchpad else SHARE_SLOT
    if any(name not in names or not names[name].is_icon_bc3 for name in (MENU_SLOT, VIEW_SLOT, source_slot)):
        return False
    return (
        texture_payload(raw, names[MENU_SLOT]) == options_payload
        and texture_payload(raw, names[VIEW_SLOT]) == texture_payload(raw, names[source_slot])
    )


def replace_icon_payload(ytd_path: Path, name: str, payload: bytes) -> None:
    raw, textures = load_ytd(ytd_path)
    texture = texture_map(textures).get(name)
    if texture is None:
        raise YtdError(f"{ytd_path.name} has no texture named {name}")
    if not texture.is_icon_bc3:
        raise YtdError(f"{name} is not a 64x64 BC3 icon texture")
    data = bytearray(raw)
    replace_named_payload(data, texture, payload)
    ytd_path.write_bytes(data)


def write_synthetic_ytd(path: Path, textures: list[tuple[str, bytes, int, int, int]]) -> Path:
    """Write a tiny RSC8 v2 dictionary for tests.

    Each item is (name, payload, width, height, dxgi_format).
    """
    names_blob = bytearray()
    name_offsets: list[int] = []
    pixel_blob = bytearray()
    pixel_offsets: list[int] = []
    for name, payload, _width, _height, _fmt in textures:
        name_offsets.append(len(names_blob))
        encoded = name.encode("latin-1") + b"\x00"
        names_blob += encoded
        names_blob += b"\x00" * ((4 - (len(encoded) % 4)) % 4)
        pixel_offsets.append(len(pixel_blob))
        pixel_blob += payload
        pad = (16 - (len(payload) % 16)) % 16
        pixel_blob += b"\x00" * pad

    count = len(textures)
    dict_size = 0x40
    ptr_list_off = dict_size
    hash_list_off = ptr_list_off + count * 8
    tex_structs_off = hash_list_off + count * 4
    tex_structs_off = (tex_structs_off + 15) & ~15
    names_off = tex_structs_off + count * TEXTURE_STRUCT_SIZE
    virt = bytearray(names_off + len(names_blob))

    struct.pack_into("<QHH", virt, DICT_HASHES_OFF, VIRTUAL_BASE + hash_list_off, count, count)
    struct.pack_into("<QHH", virt, DICT_TEXTURES_OFF, VIRTUAL_BASE + ptr_list_off, count, count)
    for index in range(count):
        tex_off = tex_structs_off + index * TEXTURE_STRUCT_SIZE
        struct.pack_into("<Q", virt, ptr_list_off + index * 8, VIRTUAL_BASE + tex_off)
        struct.pack_into("<I", virt, hash_list_off + index * 4, index)
        name, payload, width, height, fmt = textures[index]
        block_size = 16 if fmt == DXGI_BC3 else 8
        block_count = max(len(payload) // block_size, 1)
        struct.pack_into("<I", virt, tex_off + TEX_BLOCK_COUNT_OFF, block_count)
        struct.pack_into("<I", virt, tex_off + TEX_BLOCK_SIZE_OFF, block_size)
        struct.pack_into("<H", virt, tex_off + TEX_WIDTH_OFF, width)
        struct.pack_into("<H", virt, tex_off + TEX_HEIGHT_OFF, height)
        virt[tex_off + TEX_FORMAT_OFF] = fmt
        virt[tex_off + TEX_MIPS_OFF] = 1
        struct.pack_into("<Q", virt, tex_off + TEX_NAME_OFF, VIRTUAL_BASE + names_off + name_offsets[index])
        struct.pack_into("<Q", virt, tex_off + TEX_PIXELS_OFF, PHYSICAL_BASE + pixel_offsets[index])
    virt[names_off:] = names_blob

    virt_size = len(virt)
    phys_size = (len(pixel_blob) + 15) & ~15
    pixel_blob += b"\x00" * (phys_size - len(pixel_blob))
    header = bytearray(RSC8_HEADER_SIZE)
    header[0:4] = RSC8_MAGIC
    header[4] = 2
    header[5] = 0x1F
    struct.pack_into("<I", header, 8, virt_size)
    struct.pack_into("<I", header, 12, phys_size | 2)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes(header) + bytes(virt) + bytes(pixel_blob))
    return path
