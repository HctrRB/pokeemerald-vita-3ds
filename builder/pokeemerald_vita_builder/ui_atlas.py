"""Reconstruct the 126 GBA UI sprites in `ui2/ui_atlas.bin` from ROM/pak assets.

Keeping ONLY clean fonts, white fill block, and original 14x14 port glyphs
(`GENDER_MALE`, `GENDER_FEMALE`, `SHINY_STAR`) in `WebPayload`'s
`ui_atlas_clean.bin` eliminates all GBA artwork from the payload while
reproducing the complete UI2A v3 atlas purely in Python without Pillow.
"""

from __future__ import annotations

import struct
import zlib
from typing import Callable

from .recipe import RecipeError, lz77_decompress

UI2A_MAGIC = b"UI2A"
UI2A_VERSION = 3
HEADER_FMT = "<4sHHHHHHHHHH"
HEADER_SIZE = 24
FONT_FMT = "<BBBBHH"
GLYPH_FMT = "<HHHBBbbBB"
SPRITE_FMT = "<HHHHH"

BALLS = ("poke", "great", "ultra", "master", "safari", "net", "dive", "nest", "repeat", "timer", "luxury", "premier")
STATUS = ("PSN", "PAR", "SLP", "FRZ", "BRN", "PKRS", "FNT")
TYPES = (
    ("normal", 1),
    ("fight", 1),
    ("flying", 2),
    ("poison", 2),
    ("ground", 1),
    ("rock", 1),
    ("bug", 3),
    ("ghost", 2),
    ("steel", 1),
    ("mystery", 3),
    ("fire", 1),
    ("water", 2),
    ("grass", 3),
    ("electric", 1),
    ("psychic", 2),
    ("ice", 2),
    ("dragon", 3),
    ("dark", 1),
)
CONTEST = (
    ("contest_cool", 1),
    ("contest_beauty", 2),
    ("contest_cute", 2),
    ("contest_smart", 3),
    ("contest_tough", 1),
)
RIBBON_GFX = (
    [(0, 1)]
    + [(1 + r, 1 + c) for c in range(5) for r in range(4)]
    + [(5, 1), (6, 1), (7, 2), (8, 3), (9, 2), (9, 4), (9, 5), (10, 4), (10, 5), (11, 1), (11, 2)]
)


def sprite_id_names() -> list[str]:
    """Exact sprite name list matching tools/ui2/build_atlas.py `UI_SPR_*` IDs."""
    names = [f"BALL_{b.upper()}" for b in BALLS]
    names += ["START_BAG", "START_POKENAV"]
    for g in ("MALE", "FEMALE"):
        names += [f"BAG_{g}_{f}" for f in range(1, 6)]
    names += [f"PHONE_{f}" for f in range(8)]
    names += ["GENDER_MALE", "GENDER_FEMALE", "SHINY_STAR", "HOENN_MAP"]
    names += [f"RIBBON_{r}" for r in range(32)]
    names += ["HEAD_BRENDAN", "HEAD_MAY"]
    names += [f"BADGE_{i}" for i in range(1, 9)]
    for metal in ("SILVER", "GOLD"):
        names += [f"FRONTIER_{metal}_{i}" for i in range(1, 8)]
    names += [f"STATUS_{s}" for s in STATUS]
    names += ["HOLD_ITEM", "HOLD_MAIL"]
    names += [f"TYPE_{name.upper()}" for name, _ in TYPES + CONTEST]
    names += [f"BATTLE_BALL_{name}" for name in ("OK", "EMPTY", "STATUS", "FAINTED")]
    names.append("BATTLE_CAUGHT")
    return names


SPRITE_NAMES = sprite_id_names()
CLEAN_PORT_SPRITES = frozenset(("GENDER_MALE", "GENDER_FEMALE", "SHINY_STAR"))


def _bgr555_to_rgba5551(colour: int) -> int:
    return ((colour & 31) << 11) | (((colour >> 5) & 31) << 6) | (((colour >> 10) & 31) << 1) | 1


def _pal16(gbapal: bytes, offset: int = 0) -> list[int]:
    cols = struct.unpack_from("<16H", gbapal, offset)
    return [0] + [_bgr555_to_rgba5551(c) for c in cols[1:]]


def _decode_4bpp(tiles: bytes, pal: list[int], w: int, h: int, frame: int = 0) -> list[int]:
    tx = w // 8
    ty = h // 8
    tile_base = frame * tx * ty
    out = [0] * (w * h)
    for r in range(ty):
        for c in range(tx):
            tb = (tile_base + r * tx + c) * 32
            for y in range(8):
                for x in range(8):
                    b = tiles[tb + y * 4 + (x >> 1)]
                    ci = (b >> 4) if (x & 1) else (b & 0xF)
                    if ci:
                        out[(r * 8 + y) * w + (c * 8 + x)] = pal[ci]
    return out


def _nearest_64_to_32(px64: list[int]) -> list[int]:
    return [px64[(2 * y + 1) * 64 + (2 * x + 1)] for y in range(32) for x in range(32)]


def _parse_header(atlas: bytes) -> tuple[int, int, int, list[tuple[int, int, int, int, int]]]:
    if len(atlas) < HEADER_SIZE or atlas[:4] != UI2A_MAGIC:
        raise RecipeError("Invalid UI2A atlas header")
    ver, tw, th, _wx, _wy, _ww, _wh, fc, gc, sc = struct.unpack_from("<HHHHHHHHHH", atlas, 4)
    if ver != UI2A_VERSION:
        raise RecipeError(f"Unsupported UI2A atlas version {ver}")
    sprites_at = HEADER_SIZE + fc * 8 + gc * 12
    pixels_at = sprites_at + sc * 10
    if pixels_at + tw * th * 2 > len(atlas):
        raise RecipeError("Truncated UI2A atlas payload")
    rects = [struct.unpack_from(SPRITE_FMT, atlas, sprites_at + i * 10) for i in range(sc)]
    return tw, th, pixels_at, rects


def strip_ui_atlas(atlas: bytes) -> bytes:
    """Zero out the 126 GBA UI sprites in a UI2A v3 atlas, keeping fonts and clean art."""
    tw, _th, pixels_at, rects = _parse_header(atlas)
    buf = bytearray(atlas)
    for sid, x, y, w, h in rects:
        if SPRITE_NAMES[sid] in CLEAN_PORT_SPRITES:
            continue
        zero_row = b"\x00" * (w * 2)
        for row in range(h):
            off = pixels_at + ((y + row) * tw + x) * 2
            buf[off : off + w * 2] = zero_row
    return bytes(buf)


def _decode_gba_sprites(get_asset: Callable[[str], bytes]) -> dict[str, tuple[int, int, list[int]]]:
    """Decode all 126 fixed GBA UI sprites directly from packaged asset blobs."""

    def read_plain(path: str) -> bytes:
        raw = get_asset(path)
        return lz77_decompress(raw, 0) if path.endswith(".lz") else raw

    out: dict[str, tuple[int, int, list[int]]] = {}

    for b in BALLS:
        bt = read_plain(f"graphics/balls/{b}.4bpp.lz")
        bp = _pal16(read_plain(f"graphics/balls/{b}.gbapal.lz"))
        out[f"BALL_{b.upper()}"] = (16, 16, _decode_4bpp(bt, bp, 16, 16, 0))

    bag_pal = _pal16(read_plain("graphics/bag/bag.gbapal.lz"))
    bag_m = read_plain("graphics/bag/bag_male.4bpp.lz")
    bag_f = read_plain("graphics/bag/bag_female.4bpp.lz")
    out["START_BAG"] = (32, 32, _nearest_64_to_32(_decode_4bpp(bag_m, bag_pal, 64, 64, 0)))
    for f in range(1, 6):
        out[f"BAG_MALE_{f}"] = (64, 64, _decode_4bpp(bag_m, bag_pal, 64, 64, f))
        out[f"BAG_FEMALE_{f}"] = (64, 64, _decode_4bpp(bag_f, bag_pal, 64, 64, f))

    pnav_t = read_plain("graphics/pokenav/nav_icon.4bpp.lz")
    pnav_p = _pal16(read_plain("graphics/pokenav/nav_icon.gbapal"))
    out["START_POKENAV"] = (32, 32, _decode_4bpp(pnav_t, pnav_p, 32, 32, 0))

    ph_t = read_plain("graphics/pokenav/match_call/nav_icon.4bpp.lz")
    ph_p = _pal16(read_plain("graphics/pokenav/match_call/nav_icon.gbapal"))
    for f in range(8):
        out[f"PHONE_{f}"] = (32, 32, _decode_4bpp(ph_t, ph_p, 32, 32, f))

    map_t = read_plain("graphics/pokenav/region_map/map.8bpp.lz")
    map_bin = read_plain("graphics/pokenav/region_map/map.bin.lz")
    map_pal_raw = read_plain("graphics/pokenav/region_map/map.gbapal")
    map_pal = [_bgr555_to_rgba5551(c) for c in struct.unpack_from(f"<{len(map_pal_raw) // 2}H", map_pal_raw, 0)]
    hoenn = [0] * (224 * 120)
    for y in range(120):
        sy = y + 16
        for x in range(224):
            sx = x + 8
            tile_idx = map_bin[(sy >> 3) * 64 + (sx >> 3)]
            tb = tile_idx * 64
            val = map_t[tb + (sy & 7) * 8 + (sx & 7)] if tb + 64 <= len(map_t) else 0
            hoenn[y * 224 + x] = map_pal[val - 112] if 112 <= val < 144 else map_pal[0]
    out["HOENN_MAP"] = (224, 120, hoenn)

    rib_t = read_plain("graphics/pokenav/ribbons/icons_big.4bpp.lz")
    rib_pals = {i: _pal16(read_plain(f"graphics/pokenav/ribbons/icons{i}.gbapal")) for i in range(1, 6)}
    for rid, (frm, pal_id) in enumerate(RIBBON_GFX):
        out[f"RIBBON_{rid}"] = (32, 32, _decode_4bpp(rib_t, rib_pals[pal_id], 32, 32, frm))

    for tr in ("brendan", "may"):
        ht = read_plain(f"graphics/pokenav/region_map/{tr}_icon.4bpp")
        hp = _pal16(read_plain(f"graphics/pokenav/region_map/{tr}_icon.gbapal"))
        out[f"HEAD_{tr.upper()}"] = (16, 16, _decode_4bpp(ht, hp, 16, 16, 0))

    bd_t = read_plain("graphics/trainer_card/badges.4bpp.lz")
    bd_p = _pal16(read_plain("graphics/trainer_card/badges.gbapal"))
    full_badges = _decode_4bpp(bd_t, bd_p, 128, 16, 0)
    for i in range(8):
        out[f"BADGE_{i + 1}"] = (16, 16, [full_badges[y * 128 + i * 16 + x] for y in range(16) for x in range(16)])

    med_t = read_plain("graphics/frontier_pass/medals.4bpp.lz")
    for metal in ("silver", "gold"):
        med_p = _pal16(read_plain(f"graphics/frontier_pass/{metal}.gbapal"))
        for i in range(7):
            out[f"FRONTIER_{metal.upper()}_{i + 1}"] = (16, 16, _decode_4bpp(med_t, med_p, 16, 16, i))

    st_t = read_plain("graphics/interface/status_icons.4bpp.lz")
    st_p = _pal16(read_plain("graphics/interface/status_icons.gbapal.lz"))
    for row, name in enumerate(STATUS):
        out[f"STATUS_{name}"] = (32, 8, _decode_4bpp(st_t, st_p, 32, 8, row))

    hold_t = read_plain("graphics/party_menu/hold_icons.4bpp")
    hold_p = _pal16(read_plain("graphics/party_menu/hold_icons.gbapal"))
    out["HOLD_ITEM"] = (8, 8, _decode_4bpp(hold_t, hold_p, 8, 8, 0))
    out["HOLD_MAIL"] = (8, 8, _decode_4bpp(hold_t, hold_p, 8, 8, 1))

    mt_t = read_plain("graphics/types/move_types.4bpp.lz")
    mt_p = read_plain("graphics/types/move_types.gbapal.lz")
    mt_pals = {i: _pal16(mt_p, (i - 1) * 32) for i in (1, 2, 3)}
    for frm, (name, pal_slot) in enumerate(TYPES + CONTEST):
        out[f"TYPE_{name.upper()}"] = (32, 16, _decode_4bpp(mt_t, mt_pals[pal_slot], 32, 16, frm))

    bdsp_t = read_plain("graphics/battle_interface/ball_display.4bpp")
    bdsp_p = _pal16(read_plain("graphics/battle_interface/ball_display.gbapal"))
    full_bd = _decode_4bpp(bdsp_t, bdsp_p, 32, 8, 0)
    for f, name in enumerate(("OK", "EMPTY", "STATUS", "FAINTED")):
        out[f"BATTLE_BALL_{name}"] = (8, 8, [full_bd[y * 32 + f * 8 + x] for y in range(8) for x in range(8)])

    bc_t = read_plain("graphics/battle_interface/ball_caught_indicator.4bpp")
    out["BATTLE_CAUGHT"] = (8, 8, _decode_4bpp(bc_t, bdsp_p, 8, 8, 0))
    return out


def rebuild_ui_atlas(
    clean_atlas: bytes,
    get_asset: Callable[[str], bytes],
    expected_crc: int | None = None,
) -> bytes:
    """Restore all 126 GBA UI sprites into a stripped UI2A v3 atlas."""
    tw, _th, pixels_at, rects = _parse_header(clean_atlas)
    buf = bytearray(clean_atlas)
    decoded = _decode_gba_sprites(get_asset)
    for sid, x, y, w, h in rects:
        name = SPRITE_NAMES[sid]
        if name in CLEAN_PORT_SPRITES:
            continue
        sw, sh, px = decoded[name]
        if (sw, sh) != (w, h):
            raise RecipeError(f"UI sprite {name} dimensions mismatch ({sw}x{sh} vs {w}x{h})")
        for row in range(h):
            off = pixels_at + ((y + row) * tw + x) * 2
            struct.pack_into(f"<{w}H", buf, off, *px[row * w : (row + 1) * w])
    result = bytes(buf)
    if expected_crc is not None:
        crc = zlib.crc32(result) & 0xFFFFFFFF
        if crc != expected_crc:
            raise RecipeError(f"ui2/ui_atlas.bin CRC mismatch ({crc:08x}/{expected_crc:08x})")
    return result
