import hashlib
import io
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pokeemerald_vita_builder.errors import BuilderError
from pokeemerald_vita_builder.rom import ROM_SIZE, check_rom_bytes, load_rom

ROOT = Path(__file__).resolve().parents[2]


def archive(entries, compression=zipfile.ZIP_DEFLATED):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=compression) as dest:
        for name, data in entries:
            dest.writestr(name, data)
    return output.getvalue()


def edit_directory(data, field, fmt, value):
    data = bytearray(data)
    end = len(data) - 22
    directory, = struct.unpack_from("<I", data, end + 16)
    struct.pack_into(fmt, data, directory + field, value)
    return bytes(data)


def fixtures():
    rom = bytes(0xAC) + b"BPEE" + bytes(0x10)
    stored = archive([("dump.gba", rom)], zipfile.ZIP_STORED)
    compressed = archive([("dump.gba", rom)])
    manifest = b'{"kind":"emeraldvita-web-payload"}'
    return rom, {
        "valid.zip": compressed,
        "stored.zip": stored,
        "multiple.zip": archive([("one.gba", rom), ("two.gba", rom)]),
        "encrypted.zip": edit_directory(compressed, 8, "<H", 1),
        "truncated.zip": compressed[:-24],
        "oversized.zip": edit_directory(compressed, 24, "<I", ROM_SIZE + 1),
        "excess.zip": edit_directory(compressed, 24, "<I", len(rom) - 1),
        "bad-stored.zip": edit_directory(stored, 20, "<I", len(rom) + 1),
        "invalid-deflate.zip": compressed[:38] + b"\x07" + compressed[39:],
        "large-container.zip": archive([
            ("web-manifest.json", manifest), ("payload/multilingual-data", bytes(ROM_SIZE + 1)),
        ], zipfile.ZIP_STORED),
        "large-manifest.zip": archive([("web-manifest.json", manifest + bytes(1024 * 1024))]),
    }


class ZipRomTests(unittest.TestCase):
    def setUp(self):
        self.rom, self.files = fixtures()
        self.normalized = self.rom.ljust(ROM_SIZE, b"\xff")
        self.allowed = (hashlib.sha1(self.normalized).hexdigest(),)

    def test_normalizes_trimmed_archived_rom(self):
        with tempfile.TemporaryDirectory() as work:
            for name in ("valid.zip", "stored.zip"):
                with self.subTest(name=name):
                    path = Path(work) / name
                    path.write_bytes(self.files[name])
                    self.assertEqual(self.normalized, load_rom(path, self.allowed).data)
                    self.assertEqual(self.normalized, check_rom_bytes(self.files[name], path, self.allowed).data)

    def test_rejects_bad_archives(self):
        cases = {
            "multiple.zip": "rom_zip_contents",
            "encrypted.zip": "rom_unreadable",
            "truncated.zip": "rom_unreadable",
            "oversized.zip": "rom_too_large",
            "excess.zip": "rom_unreadable",
            "invalid-deflate.zip": "rom_unreadable",
        }
        for name, code in cases.items():
            with self.subTest(name=name), self.assertRaises(BuilderError) as raised:
                check_rom_bytes(self.files[name], Path(name), self.allowed)
            self.assertEqual(code, raised.exception.code)

    def test_plain_rom_path_is_bounded(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "dump.gba"
            with path.open("wb") as stream:
                stream.truncate(ROM_SIZE + 1)
            with self.assertRaises(BuilderError) as raised:
                load_rom(path, self.allowed)
            self.assertEqual("rom_too_large", raised.exception.code)


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--web":
        rom, files = fixtures()
        with tempfile.TemporaryDirectory() as work:
            directory = Path(work)
            for name, data in files.items():
                (directory / name).write_bytes(data)
            (directory / "metadata.json").write_text(json.dumps({
                "sha1": hashlib.sha1(rom.ljust(ROM_SIZE, b"\xff")).hexdigest(),
                "trimmedSize": len(rom),
            }), encoding="utf-8")
            subprocess.run(["node", ROOT / "builder/tests/test_rom_zip.mjs", directory], check=True)
    else:
        unittest.main()

