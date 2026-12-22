"""Lector parcial de font.py (Jessi Ray Godsibb, MIT). Solo lectura.
Se ha limitado al formato USA normal y a las operaciones de consulta.
Ver tecnico/Licencia_lector.txt. Distribución de píxeles según poketony.
"""
from __future__ import annotations
import hashlib
from typing import List, Optional, Sequence, Tuple
HEADER = 0x20
BLOCK = 0x3C000
SHEET_W, SHEET_H = 640, 768
CELL_W, CELL_H = 20, 24
CELLS_PER_ROW = SHEET_W // CELL_W          # 32
CELLS_PER_SHEET = CELLS_PER_ROW * (SHEET_H // CELL_H)   # 1024
METRICS_OFF = 2 * (HEADER + BLOCK)         # 0x78040
FULLWIDTH = (0, 19)                        # metrics pair meaning "not proportional"


class FontError(ValueError):
    pass

# --- GS swizzle tables (PS2 GS PSMCT32 / PSMT4 page/block/column layout) ---
_BLOCK32 = [0, 1, 4, 5, 16, 17, 20, 21, 2, 3, 6, 7, 18, 19, 22, 23,
            8, 9, 12, 13, 24, 25, 28, 29, 10, 11, 14, 15, 26, 27, 30, 31]
_COLWORD32 = [0, 1, 4, 5, 8, 9, 12, 13, 2, 3, 6, 7, 10, 11, 14, 15]
_BLOCK4 = [0, 2, 8, 10, 1, 3, 9, 11, 4, 6, 12, 14, 5, 7, 13, 15,
           16, 18, 24, 26, 17, 19, 25, 27, 20, 22, 28, 30, 21, 23, 29, 31]
_COLWORD4 = [
    [0, 1, 4, 5, 8, 9, 12, 13, 0, 1, 4, 5, 8, 9, 12, 13,
     0, 1, 4, 5, 8, 9, 12, 13, 0, 1, 4, 5, 8, 9, 12, 13,
     2, 3, 6, 7, 10, 11, 14, 15, 2, 3, 6, 7, 10, 11, 14, 15,
     2, 3, 6, 7, 10, 11, 14, 15, 2, 3, 6, 7, 10, 11, 14, 15,
     8, 9, 12, 13, 0, 1, 4, 5, 8, 9, 12, 13, 0, 1, 4, 5,
     8, 9, 12, 13, 0, 1, 4, 5, 8, 9, 12, 13, 0, 1, 4, 5,
     10, 11, 14, 15, 2, 3, 6, 7, 10, 11, 14, 15, 2, 3, 6, 7,
     10, 11, 14, 15, 2, 3, 6, 7, 10, 11, 14, 15, 2, 3, 6, 7],
    [8, 9, 12, 13, 0, 1, 4, 5, 8, 9, 12, 13, 0, 1, 4, 5,
     8, 9, 12, 13, 0, 1, 4, 5, 8, 9, 12, 13, 0, 1, 4, 5,
     10, 11, 14, 15, 2, 3, 6, 7, 10, 11, 14, 15, 2, 3, 6, 7,
     10, 11, 14, 15, 2, 3, 6, 7, 10, 11, 14, 15, 2, 3, 6, 7,
     0, 1, 4, 5, 8, 9, 12, 13, 0, 1, 4, 5, 8, 9, 12, 13,
     0, 1, 4, 5, 8, 9, 12, 13, 0, 1, 4, 5, 8, 9, 12, 13,
     2, 3, 6, 7, 10, 11, 14, 15, 2, 3, 6, 7, 10, 11, 14, 15,
     2, 3, 6, 7, 10, 11, 14, 15, 2, 3, 6, 7, 10, 11, 14, 15],
]
_COLBYTE4 = ([0] * 8 + [2] * 8 + [4] * 8 + [6] * 8) * 2 + \
            ([1] * 8 + [3] * 8 + [5] * 8 + [7] * 8) * 2


def _ct32_word(x: int, y: int, dbw: int = 0x140) -> int:
    page = ((y >> 5) * (dbw >> 6)) + (x >> 6)
    px, py = x & 63, y & 31
    block = _BLOCK32[(px >> 3) + (py >> 3) * 8]
    bx, by = px & 7, py & 7
    return page * 2048 + block * 64 + (by >> 1) * 16 + _COLWORD32[bx + (by & 1) * 8]


def _t4_word(x: int, y: int, dbp: int, dbw: int = 64) -> Tuple[int, int]:
    dbw2 = dbw >> 1
    page = ((y >> 7) * ((dbw2 + 127) >> 7)) + (x >> 7)
    px, py = x & 127, y & 127
    block = _BLOCK4[(px >> 5) + (py >> 4) * 4]
    bx, by = px & 31, py & 15
    col = by >> 2
    cx, cy = bx, by & 3
    word = dbp * 64 + page * 2048 + block * 64 + col * 16 + _COLWORD4[col & 1][cx + cy * 32]
    return word, _COLBYTE4[cx + cy * 32]


_MAP: Optional[Tuple[list, list]] = None


def _layout() -> Tuple[list, list]:
    """Per sheet pixel (row-major 640x768): (byte offset in block, nibble shift).

    Same for both blocks. Built once (~1 s, pure Python) and cached.
    """
    global _MAP
    if _MAP is not None:
        return _MAP
    # GS word address -> block byte offset of that word, for the CT32 upload
    gs_to_byte = {}
    for y in range(192):
        for x in range(320):
            gs_to_byte[_ct32_word(x, y)] = (y * 320 + x) * 4
    offs = [0] * (SHEET_W * SHEET_H)
    shifts = [0] * (SHEET_W * SHEET_H)
    i = 0
    for tile in range(SHEET_H // 128):
        dbp = (tile * SHEET_W) // 4
        for row in range(128):
            for col in range(SHEET_W):
                word, cb = _t4_word(col, row, dbp)
                offs[i] = gs_to_byte[word] + (cb >> 1)
                shifts[i] = 4 if (cb & 1) else 0
                i += 1
    _MAP = (offs, shifts)
    return _MAP


# The last few blocks decoded and encoded, by content: the editor's preview of a new
# script reads the retail fonts and writes rebuilt ones on every scan, and the pure-Python
# loops below take about 0.1 s a block. Callers get their own copies.
_DECODED: "dict" = {}
_ENCODED: "dict" = {}
_CACHE_MAX = 8


def _remember(table: dict, key, value) -> None:
    table.pop(key, None)
    table[key] = value
    while len(table) > _CACHE_MAX:
        del table[next(iter(table))]


def decode_block(block: bytes) -> Tuple[bytearray, bytearray]:
    """One 0x3C000 block -> two 640x768 sheets of values 0..3 (row-major)."""
    key = hashlib.sha1(block).digest()
    got = _DECODED.get(key)
    if got is not None:
        return bytearray(got[0]), bytearray(got[1])
    offs, shifts = _layout()
    lo = bytearray(SHEET_W * SHEET_H)
    hi = bytearray(SHEET_W * SHEET_H)
    for i in range(SHEET_W * SHEET_H):
        nib = (block[offs[i]] >> shifts[i]) & 0xF
        lo[i] = nib & 3
        hi[i] = nib >> 2
    _remember(_DECODED, key, (bytes(lo), bytes(hi)))
    return lo, hi


FALLBACK_CELL = 0x7F
EXTRA_KANJI_BASE = 3989          # 0xF95, FUN_00197988
PROP_CELL_SHIFT = 576            # a proportional glyph is drawn from sheet 0, cell + 18 rows
FIXED_ADVANCE = 19


def xs2_cell(lead: int, trail: int, extra: Sequence[Tuple[int, int]] = (), a9: bool = True) -> int:
    """The font cell of a two-byte code: USA ``FUN_001979e0`` (Japan 0x197880).

    ``extra`` is the executable's extra-kanji list as (lead, trail) pairs;
    ``a9`` is False for the Japanese and demo builds, whose function has no
    case for lead 0xA9."""
    lead &= 0xFF
    trail &= 0xFF
    if lead < 0xB0:
        if lead == 0xA1:
            return (trail - 0xA1) & 0xFFFF
        if lead == 0xA2:
            base = {0xA0: 0x5D, 0xE0: 0x6C, 0xF0: 0x75}.get(trail & 0xF0)
            return FALLBACK_CELL if base is None else (trail & 0x0F) + base
        if lead == 0xA3:
            h = trail & 0xE0
            if h == 0xA0:
                return (trail & 0x0F) + 0x80
            if h == 0xC0:
                return (trail & 0x1F) + 0x89
            if h == 0xE0:
                return (trail & 0x1F) + 0xA3
            return FALLBACK_CELL
        if lead == 0xA4:
            return trail + 0x1F
        if lead == 0xA5:
            return trail + 0x7F
        if lead == 0xA6:
            return (trail & 0x1F) + (0x17F if trail < 0xC0 else 0x197)
        if lead == 0xA7:
            return trail + (0x100 if trail > 0xCF else 0x10F)
        if lead == 0xA8:
            return trail + 0x15F
        if lead == 0xA9 and a9:
            return trail + 0x100
        if lead == 0xAD:
            return trail + 0x17F
        return FALLBACK_CELL
    if lead < 0xD0:
        return (lead * 94 + trail - 0x3D41) & 0xFFFF
    for i, pair in enumerate(extra):
        if tuple(pair) == (lead, trail):
            return EXTRA_KANJI_BASE + i
    return FALLBACK_CELL


def us_two_byte(lead: int, trail: int) -> bool:
    """Pares de bytes admitidos por la edición USA."""
    if trail == 0:
        return False
    if lead in (0xA4, 0xA6, 0xAD):
        return True
    if lead == 0xA1:
        return trail in (0xBD, 0xDA, 0xDB, 0xDF, 0xF9, 0xFA, 0xFB)
    if lead == 0xA2:
        return trail in (0xA2, 0xA3, 0xA4, 0xF6)
    return False



class Font:
    def __init__(self, headers: List[bytes], sheets: List[bytearray],
                 metrics: List[Tuple[int, int]], tail: bytes = b""):
        self.headers = headers        # two 0x20-byte headers
        self.sheets = sheets          # four 640*768 bytearrays, values 0..3
        self.metrics = metrics        # (left, right) per slot
        self.tail = tail              # bytes after the metrics, if any

    @classmethod
    def from_bytes(cls, data: bytes) -> "Font":
        if len(data) < METRICS_OFF:
            raise FontError(f"font file too short ({len(data)} bytes)")
        headers, sheets = [], []
        for m in range(2):
            base = m * (HEADER + BLOCK)
            headers.append(bytes(data[base:base + HEADER]))
            lo, hi = decode_block(data[base + HEADER:base + HEADER + BLOCK])
            sheets += [lo, hi]
        rest = data[METRICS_OFF:]
        npairs = len(rest) // 2
        metrics = [(rest[2 * i], rest[2 * i + 1]) for i in range(npairs)]
        return cls(headers, sheets, metrics, bytes(rest[npairs * 2:]))

    # cells
    @property
    def cell_count(self) -> int:
        return CELLS_PER_SHEET * len(self.sheets)

    def cell(self, index: int) -> List[List[int]]:
        """24 rows of 20 values (0..3) for cell ``index``."""
        sheet = self.sheets[index // CELLS_PER_SHEET]
        i = index % CELLS_PER_SHEET
        x0, y0 = (i % CELLS_PER_ROW) * CELL_W, (i // CELLS_PER_ROW) * CELL_H
        return [list(sheet[(y0 + r) * SHEET_W + x0:(y0 + r) * SHEET_W + x0 + CELL_W])
                for r in range(CELL_H)]

    def ink_bounds(self, index: int) -> Optional[Tuple[int, int]]:
        """(leftmost, rightmost) inked columns of a cell, or None if blank."""
        cols = [c for c in range(CELL_W)
                if any(row[c] for row in self.cell(index))]
        return (cols[0], cols[-1]) if cols else None

