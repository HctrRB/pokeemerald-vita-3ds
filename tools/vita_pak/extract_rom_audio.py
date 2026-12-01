#!/usr/bin/env python3
"""Extract authentic GBA ROM WaveData samples for clean WebPayload builds.

Reads a retail Emerald GBA ROM and locates the 74 direct-sound samples that
upstream HQ asset packs replaced, writing the ROM binaries and an override
`direct_sound_data.inc` under `--out-dir` without modifying the repository.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import struct
from pathlib import Path

WAVE_HEADER = struct.Struct("<HHIII")
INCBIN_LINE_RE = re.compile(r'^([ \t]*\.incbin[ \t]+)"([^"]+)"([ \t]*)$')


def find_sample(rom: bytes, spec: dict[str, object], rel_path: str) -> bytes:
    """Locate one exact WaveData sample inside `rom` and verify its SHA-1."""
    hdr = WAVE_HEADER.pack(*spec["hdr"])  # type: ignore[arg-type]
    length = int(spec["len"])  # type: ignore[arg-type]
    expected_sha1 = str(spec["sha1"])
    limit = len(rom) - length
    pos = 0
    while True:
        pos = rom.find(hdr, pos)
        if pos < 0 or pos > limit:
            break
        chunk = rom[pos : pos + length]
        if hashlib.sha1(chunk).hexdigest() == expected_sha1:
            return chunk
        pos += 1
    raise SystemExit(
        f"extract_rom_audio: sample '{rel_path}' (len={length}, sha1={expected_sha1}) "
        "not found in supplied ROM"
    )


def write_if_changed(path: Path, data: bytes) -> None:
    """Write binary file only when bytes differ so incremental builds stay clean."""
    if path.exists() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def extract_all(
    rom_path: Path,
    manifest_path: Path,
    inc_path: Path,
    out_dir: Path,
    rel_base: Path | None = None,
) -> None:
    """Extract matched ROM WaveData binaries and emit overridden direct_sound_data.inc."""
    rom = rom_path.read_bytes()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    samples: dict[str, dict[str, object]] = manifest["samples"]
    aliases: dict[str, str] = manifest.get("aliases", {})

    bins_dir = (out_dir / "bins").resolve()
    bins_dir.mkdir(parents=True, exist_ok=True)

    def asm_inc_path(dst: Path) -> str:
        if rel_base is not None:
            return os.path.relpath(dst, rel_base).replace("\\", "/")
        return dst.as_posix()

    extracted: dict[str, bytes] = {}
    overrides: dict[str, str] = {}
    for rel_path, spec in sorted(samples.items()):
        chunk = find_sample(rom, spec, rel_path)
        extracted[rel_path] = chunk
        dst = bins_dir / Path(rel_path).name
        write_if_changed(dst, chunk)
        overrides[rel_path] = asm_inc_path(dst)

    for alias_path, target_path in sorted(aliases.items()):
        if target_path not in extracted:
            raise SystemExit(f"extract_rom_audio: missing alias target '{target_path}'")
        dst = bins_dir / Path(alias_path).name
        write_if_changed(dst, extracted[target_path])
        overrides[alias_path] = asm_inc_path(dst)

    lines = inc_path.read_text(encoding="utf-8").splitlines()
    out_lines: list[str] = []
    replaced = 0
    for line in lines:
        m = INCBIN_LINE_RE.match(line)
        if m and m.group(2) in overrides:
            out_lines.append(f'{m.group(1)}"{overrides[m.group(2)]}"{m.group(3)}')
            replaced += 1
        else:
            out_lines.append(line)

    out_inc = (out_dir / "direct_sound_data.inc").resolve()
    write_if_changed(out_inc, ("\n".join(out_lines) + "\n").encode("utf-8"))

    sed_lines = [
        f's|"{rel}"|"{dst_abs}"|'
        for rel, dst_abs in sorted(overrides.items())
    ]
    out_sed = (out_dir / "rewrite.sed").resolve()
    write_if_changed(out_sed, ("\n".join(sed_lines) + "\n").encode("utf-8"))
    print(
        f"extract_rom_audio: wrote {len(overrides)} ROM sample(s) "
        f"(replaced {replaced} .incbin lines) -> {out_inc}"
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rom", type=Path, required=True, help="Emerald GBA ROM path")
    parser.add_argument("--manifest", type=Path, required=True, help="rom_audio_hashes.json path")
    parser.add_argument("--inc", type=Path, required=True, help="sound/direct_sound_data.inc path")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output build directory")
    parser.add_argument("--rel-base", type=Path, default=None, help="Base directory for emitted .incbin paths")
    args = parser.parse_args(argv)
    extract_all(
        args.rom.resolve(),
        args.manifest.resolve(),
        args.inc.resolve(),
        args.out_dir.resolve(),
        args.rel_base.resolve() if args.rel_base else None,
    )


if __name__ == "__main__":
    main()
