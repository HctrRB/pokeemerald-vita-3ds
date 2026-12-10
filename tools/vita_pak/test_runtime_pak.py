from pathlib import Path
import argparse
import os
import struct
import subprocess
import tempfile
import zlib

from pak import ENTRY_SIZE, HEADER_SIZE, write_pak

ROOT = Path(__file__).resolve().parents[2]

PROBE = r"""
#include <assert.h>
#include <string.h>
#include "platform/vita/vita_pak_format.h"

int main(int argc, char **argv)
{
    struct VitaPak pak;
    char row[4];

    assert(argc == 7);
    assert(VitaPakFormat_OpenPath(&pak, argv[1], 0, true));
    VitaPakFormat_Close(&pak);

    assert(VitaPakFormat_OpenPath(&pak, argv[2], 0, true));
    const struct VitaPakEntry *entry = VitaPakFormat_Find(&pak, "rows");
    assert(entry != NULL);
    assert(VitaPakFormat_ReadRange(&pak, entry, 4, row, sizeof(row)));
    assert(memcmp(row, "LAST", sizeof(row)) == 0);
    assert(!VitaPakFormat_ReadRange(&pak, entry, 5, row, sizeof(row)));
    assert(!VitaPakFormat_ReadRange(&pak, entry, UINT64_MAX, row, sizeof(row)));
    VitaPakFormat_Close(&pak);

    for (int i = 3; i < argc; i++)
    {
        assert(!VitaPakFormat_OpenPath(&pak, argv[i], 0, true));
        assert(pak.fp == NULL && pak.entries == NULL && pak.header.entryCount == 0);
    }
    return 0;
}
"""


def write_corrupt_index(path, valid, field_offset, field_format, value):
    data = bytearray(valid)
    struct.pack_into(field_format, data, HEADER_SIZE + field_offset, value)
    struct.pack_into("<I", data, 56, zlib.crc32(data[HEADER_SIZE:HEADER_SIZE + ENTRY_SIZE]))
    struct.pack_into("<I", data, 60, zlib.crc32(data[:60]))
    path.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description="Exercise the Vita runtime PAK reader on the host.")
    parser.add_argument("pak", type=Path, help="PAK from the paired native build")
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "probe.c"
        source.write_text(PROBE, encoding="utf-8")
        probe = work / ("probe.exe" if os.name == "nt" else "probe")
        subprocess.run(
            [args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", "-I", ROOT / "src",
             source, ROOT / "src/platform/vita/vita_pak_format.c", "-o", probe],
            check=True,
        )

        valid_path = work / "good.pak"
        write_pak(valid_path, [("rows", b"0123LAST")], 0, bytes(20))
        valid = valid_path.read_bytes()
        truncated = work / "short-index.pak"
        truncated.write_bytes(valid[:HEADER_SIZE + ENTRY_SIZE - 1])
        past_end = work / "past-end.pak"
        write_corrupt_index(past_end, valid, 16, "<Q", len(valid) - 1)
        wrapped = work / "wrapped-offset.pak"
        write_corrupt_index(wrapped, valid, 16, "<Q", 2**64 - 2)
        compressed = work / "compressed.pak"
        write_corrupt_index(compressed, valid, 12, "<I", 1)
        subprocess.run(
            [probe, args.pak.resolve(), valid_path, truncated, past_end, wrapped, compressed],
            check=True,
        )
        print("Runtime PAK: native pack, final row, bounds, malformed index and clean mount failure passed.")


if __name__ == "__main__":
    main()

