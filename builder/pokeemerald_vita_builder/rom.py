"""Recognize and validate supported Pokémon Emerald GBA ROM dumps.

Supports retail English, Spanish, French and Italian 16 MiB dumps by SHA-1
(also accepts trimmed dumps missing trailing 0xFF padding or a ZIP archive
containing a single .gba file). Adapted from Emerald 3DS (CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import hashlib
import io
import zipfile
from dataclasses import dataclass
from pathlib import Path

from .errors import BuilderError

ENGLISH_SHA1 = "f3ae088181bf583e55daf962a92bb46f4f1d07b7"
SPANISH_SHA1 = "fe1558a3dcb0360ab558969e09b690888b846dd9"
SUPPORTED_SHA1 = ENGLISH_SHA1
ROM_PROFILES: dict[str, str] = {
    "BPEE": ENGLISH_SHA1,
    "BPES": SPANISH_SHA1,
    "BPEF": "ca666651374d89ca439007bed54d839eb7bd14d0",
    "BPEI": "1692db322400c3141c5de2db38469913ceb1f4d4",
}
ROM_SIZE = 16 * 1024 * 1024
KNOWN_CODES: dict[str, str] = {
    "BPEE": "Pokemon Emerald (USA, Europe)",
    "BPEJ": "Pokemon Emerald (Japan)",
    "BPES": "Pokemon Emerald (Spain)",
    "BPED": "Pokemon Emerald (Germany)",
    "BPEF": "Pokemon Emerald (France)",
    "BPEI": "Pokemon Emerald (Italy)",
    "AXVE": "Pokemon Ruby",
    "AXVJ": "Pokemon Ruby (Japan)",
    "AXVS": "Pokemon Ruby (Spain)",
    "AXVD": "Pokemon Ruby (Germany)",
    "AXVF": "Pokemon Ruby (France)",
    "AXVI": "Pokemon Ruby (Italy)",
    "AXPE": "Pokemon Sapphire",
    "AXPJ": "Pokemon Sapphire (Japan)",
    "AXPS": "Pokemon Sapphire (Spain)",
    "AXPD": "Pokemon Sapphire (Germany)",
    "AXPF": "Pokemon Sapphire (France)",
    "AXPI": "Pokemon Sapphire (Italy)",
    "BPRE": "Pokemon FireRed",
    "BPRJ": "Pokemon FireRed (Japan)",
    "BPRS": "Pokemon FireRed (Spain)",
    "BPRD": "Pokemon FireRed (Germany)",
    "BPRF": "Pokemon FireRed (France)",
    "BPRI": "Pokemon FireRed (Italy)",
    "BPGE": "Pokemon LeafGreen",
    "BPGJ": "Pokemon LeafGreen (Japan)",
    "BPGS": "Pokemon LeafGreen (Spain)",
    "BPGD": "Pokemon LeafGreen (Germany)",
    "BPGF": "Pokemon LeafGreen (France)",
    "BPGI": "Pokemon LeafGreen (Italy)",
}


@dataclass(frozen=True)
class Rom:
    data: bytes
    sha1: str
    title: str
    code: str
    source: Path


def _unzip(data: bytes) -> bytes:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = [n for n in zf.namelist() if n.lower().endswith((".gba", ".agb", ".bin"))]
        if len(names) != 1:
            raise BuilderError("The ZIP file must contain exactly one .gba file.", code="rom_zip_contents")
        return zf.read(names[0])


def header(data: bytes) -> tuple[str, str]:
    if len(data) < 0xC0:
        return "", ""
    title = data[0xA0:0xAC].split(b"\0")[0].decode("ascii", "replace")
    code = data[0xAC:0xB0].decode("ascii", "replace")
    return title, code


def check_rom_bytes(data: bytes, source: Path, supported: tuple[str, ...] | None = None) -> Rom:
    """Validate ROM bytes already in memory and normalize trimmed dumps."""
    if source.suffix.lower() == ".zip":
        try:
            data = _unzip(data)
        except zipfile.BadZipFile as exc:
            raise BuilderError("The ROM file could not be read.", str(exc), code="rom_unreadable") from exc
    if len(data) > ROM_SIZE:
        raise BuilderError(
            "This file is larger than a GBA cartridge; it is not the supported ROM.",
            code="rom_too_large",
        )
    if len(data) < ROM_SIZE:
        data = data + b"\xff" * (ROM_SIZE - len(data))
    title, code = header(data)
    sha1 = hashlib.sha1(data).hexdigest()
    allowed = tuple(ROM_PROFILES.values()) if supported is None else supported
    if sha1 not in allowed:
        codes = [c for c, s in ROM_PROFILES.items() if s in allowed] or ["BPEE"]
        names = " or ".join(KNOWN_CODES[c] for c in codes)
        what = KNOWN_CODES.get(code)
        if what and code not in codes:
            raise BuilderError(f"This ROM is {what}. Only {names} is supported.", code="rom_wrong_game")
        if code in codes:
            raise BuilderError(
                f"This is a {what} ROM, but not an unmodified one.",
                "Patched, hacked, or bad dumps are not supported. Use a clean dump "
                f"(SHA-1 {ROM_PROFILES[code]}).",
                code="rom_modified",
            )
        raise BuilderError(
            "This file is not a supported Emerald ROM.",
            f"Expected {names}, SHA-1 {' or '.join(ROM_PROFILES[c] for c in codes)}.",
            code="rom_unsupported",
        )
    return Rom(data=data, sha1=sha1, title=title, code=code, source=source)


def load_rom(path: Path, supported: tuple[str, ...] | None = None) -> Rom:
    path = Path(path)
    if not path.is_file():
        raise BuilderError(f"The ROM file was not found:\n{path.name}", code="rom_not_found")
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise BuilderError("The ROM file could not be read.", str(exc), code="rom_unreadable") from exc
    return check_rom_bytes(data, path, supported)
