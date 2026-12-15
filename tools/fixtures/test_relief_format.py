"""Load supported relief records and keep the live data after a malformed reload."""
import argparse
import os
from pathlib import Path
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
VOXEL = ROOT / "src/platform/voxel"


def fixture(wide, edge, variant=0):
    cells_at = 8 + 14
    layout = struct.pack("<HHHHIh", 1, 1, 1 | (0x4000 if wide else 0), 0x8001, cells_at, 16)
    cell = b"\0\0" + struct.pack("<" + ("h" if wide else "b") * 25, *([4] * 25))
    cut_at = cells_at + len(cell)
    cuts = struct.pack("<HHHH16H", 1, 1, 1, 5, *([0] * 16))
    cuts += struct.pack("<HBBHhHHBB", 1, 0, 0, variant, 4, 0xffff, 0xffff, 0, 0)
    edges = struct.pack("<4sHHHBBhhh4H", b"EDGE", 1, 0, 1, 1, 0, -1, -1, 0, 1, 2, 3, 4)
    return struct.pack("<4sHH", b"VXL4", 1, 5) + layout + cell + cuts + (edges if edge else b"") + struct.pack("<I4s", cut_at, b"CUTS")


HARNESS = r"""
#include <assert.h>
#include <stdio.h>
#include "voxel_relief.h"

static VoxelMapInstance lower = { .layoutId = 2 };
static const VoxelMapInstance *active;
uint32_t VoxelWorld_GetElevation(int32_t x, int32_t y)
{
    return y == 0 && x == 0 ? 15 : 3;
}

const VoxelMapInstance *VoxelWorld_GetInstanceAt(int32_t x, int32_t y)
{
    return x == 0 && y == -1 ? active : NULL;
}
static void install(const char *source)
{
    FILE *from = fopen(source, "rb");
    FILE *to = fopen("voxel/relief.bin", "wb");
    size_t n;
    char data[4096];
    assert(from && to);
    while ((n = fread(data, 1, sizeof(data), from)) != 0)
        assert(fwrite(data, 1, n, to) == n);
    assert(!ferror(from) && fclose(from) == 0 && fclose(to) == 0);
}
int main(int argc, char **argv)
{
    const VoxelMapInstance layout = { .layoutId = 1 };
    const int16_t *old;
    VoxelEdgeFill fill;
    assert(argc >= 7);
    install(argv[1]);
    assert(VoxelRelief_Init());
    assert(VoxelRelief_Base(&layout) == 1.0f);
    assert(VoxelRelief_Cell(&layout, 0, 0)[0] == 4);
    assert(!VoxelRelief_EdgeFill(1, 1, 0, 0, &fill));
    install(argv[2]);
    assert(VoxelRelief_Init());
    assert(VoxelRelief_EdgeFill(1, 1, 0, 0, &fill));
    assert(VoxelRelief_OpenAir(1) && !VoxelRelief_OpenAir(2));
    int32_t tile, wall;
    const int16_t *below = VoxelRelief_Under(&layout, 0, 0, &tile, &wall);
    assert(below && below[0] == -32 && below[24] == -8 && tile == 368 && wall == -1);
    assert(!VoxelRelief_Under(&layout, -1, 0, NULL, NULL));
    active = &lower;
    assert(VoxelRelief_DeckOffset(&layout, 0.5f, 0.5f, 4) == 0.0f);
    assert(VoxelRelief_DeckOffset(&layout, 0.5f, 0.5f, 3) < 0.0f);
    active = NULL;
    old = VoxelRelief_Cell(&layout, 0, 0);
    for (int i = 3; i < argc - 2; i++)
    {
        install(argv[i]);
        assert(!VoxelRelief_Init());
        assert(VoxelRelief_OpenAir(1));
        assert(VoxelRelief_Under(&layout, 0, 0, NULL, NULL) == below);
        assert(VoxelRelief_Cell(&layout, 0, 0) == old && old[0] == 4);
        assert(VoxelRelief_CutCount() == 1);
    }
    for (int i = argc - 2; i < argc; i++)
    {
        install(argv[i]);
        assert(VoxelRelief_Init() && VoxelRelief_CutCount() > 0);
    }
    VoxelRelief_Shutdown();
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    parser.add_argument("--localized", required=True, type=Path)
    args = parser.parse_args()
    narrow = fixture(False, False)
    wide = fixture(True, True, 0xffff)
    invalid_variant = fixture(True, True, 1)
    invalid_offset = bytearray(wide)
    struct.pack_into("<I", invalid_offset, 16, 0xffffffff)
    truncated_edge = wide[:-9] + wide[-8:]
    duplicate = wide[:-8] + struct.pack("<4s4H", b"OPEN", 2, 0, 1, 1) + wide[-8:]
    row = struct.pack("<HBBHH25h", 1, 0, 0, 368, 0xffff, *range(-32, -7))
    bad_order = wide[:-8] + struct.pack("<4sHH", b"UNDR", 2, 0) + row * 2 + wide[-8:]
    wide = wide[:-8] + struct.pack("<4sHH", b"UNDR", 1, 0) + row + wide[-8:]
    wide = wide[:-8] + struct.pack("<4s3H", b"OPEN", 1, 0, 1) + wide[-8:]
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text(HARNESS, encoding="utf-8")
        (work / "voxel").mkdir()
        inputs = []
        for i, data in enumerate((narrow, wide, invalid_variant, invalid_offset, truncated_edge, duplicate, bad_order)):
            file = work / f"{i}.vxl"
            file.write_bytes(data)
            inputs.append(file)
        subprocess.run(
            [args.cc, "-std=c99", "-DPORT_LOG(...)=", "-I", VOXEL, VOXEL / "voxel_relief.c",
             source, "-lm", "-o", binary], check=True,
        )
        subprocess.run(
            [binary, *inputs, ROOT / "assets/voxel/relief.bin", args.localized.resolve()],
            cwd=work, check=True,
        )
    print("Relief: narrow, wide, CUTS sentinel, EDGE, installed EN/ES and failed reloads passed.")


if __name__ == "__main__":
    main()

