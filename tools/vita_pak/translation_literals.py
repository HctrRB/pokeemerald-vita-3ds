"""Identify fan-catalog text in compiled Vita bundles.

Adapted from Emerald 3DS (CC BY-NC-SA 4.0, NOTICE.md).
"""

import sys
from pathlib import Path

from pokeemerald_vita_builder import recipe as rcp


CONTROL_CODES = {"n": 0xFE, "l": 0xFA, "p": 0xFB}

EOS = 0xFF

SHORTEST_TEXT = 6   # shorter runs of a translation are credited only as a whole text

SHORTEST_WHOLE = 4  # a whole short text ("SIM" + terminator), right after another string or a 0

def translation_texts(catalog: Path, decomp: Path) -> tuple[set[bytes], set[bytes]]:
    """The texts of a translation catalog (tools/locales/pt_br) as the game
    holds them: each run of plain characters and line codes, cut at the
    placeholders ({PLAYER}...), the terminator included where the text ends.
    Runs shorter than SHORTEST_TEXT bytes are left out, except a whole text
    of at least SHORTEST_WHOLE bytes (a short name, "SIM"), returned apart:
    it is credited only where a string starts."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import localize_portuguese
    codes = localize_portuguese.Charset(decomp).codes
    runs: set[bytes] = set()
    shorts: set[bytes] = set()
    for path in sorted(catalog.rglob("*.txt")):
        relative = path.relative_to(catalog)
        if relative.parts[0] == "referencia":
            continue
        script = localize_portuguese.is_script(relative.with_suffix("").as_posix())
        for entry in localize_portuguese.read_catalog(path):
            run, text, i = bytearray(), entry.text, 0
            whole = "{" not in text

            def close():
                if len(run) >= SHORTEST_TEXT:
                    runs.add(bytes(run))
                elif whole and len(run) >= SHORTEST_WHOLE and run[-1] == EOS:
                    shorts.add(bytes(run))
                run.clear()

            while i < len(text):
                c = text[i]
                if c == "\\" and i + 1 < len(text) and text[i + 1] in CONTROL_CODES:
                    run.append(CONTROL_CODES[text[i + 1]])
                    i += 2
                elif c == "{":
                    close()
                    end = text.find("}", i)
                    i = len(text) if end < 0 else end + 1
                elif c == "$":
                    run.append(EOS)
                    close()
                    i += 1
                elif c in codes:
                    run.append(codes[c])
                    i += 1
                else:
                    close()
                    i += 1
            if run and not script:
                run.append(EOS)   # _("...") ends the string
            close()
    return runs, shorts

def translation_mask(data: bytes, runs: set[bytes], shorts: set[bytes] = frozenset()) -> bytearray:
    """1 where `data` holds one of the translation's texts (a whole short
    text only right after a terminator or a 0, where a string starts)."""
    mask = bytearray(len(data))
    for short in shorts:
        pos = data.find(short)
        while pos >= 0:
            if pos == 0 or data[pos - 1] in (0x00, EOS):
                mask[pos:pos + len(short)] = b"\x01" * len(short)
            pos = data.find(short, pos + 1)
    if not runs:
        return mask
    by_head: dict[bytes, list[bytes]] = {}
    for run in runs:
        by_head.setdefault(run[:SHORTEST_TEXT], []).append(run)
    heads = by_head.keys()
    for pos in range(len(data) - SHORTEST_TEXT + 1):
        head = data[pos:pos + SHORTEST_TEXT]
        if head in heads:
            for run in by_head[head]:
                if data.startswith(run, pos):
                    mask[pos:pos + len(run)] = b"\x01" * len(run)
    return mask


def literal_ranges(ops, rom):
    """Yield the output offset, recipe offset and length of each literal operation."""
    output = 0
    for op in ops:
        tag = op[0]
        if tag in ("C", "F", "L"):
            length = op[2]
        elif tag == "R":
            length = op[3] * op[4]
        elif tag == "Z":
            length = len(rcp.lz77_decompress(rom, op[1]))
        else:
            raise ValueError(f"unexpected operation in catalog bundle: {tag}")
        if tag == "L":
            yield output, op[1], length
        output += length
