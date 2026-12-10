"""Exercise the VXB8/VXB9 runtime loader and preserve the active dataset on failure."""
import argparse
import os
from pathlib import Path
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
VOXEL = ROOT / "src/platform/voxel"


def building_pack(version):
    conditioned = version == 9
    header = struct.pack("<4s6HI2H", f"VXB{version}".encode(), 1, 1, 1, 1, 1, 0, 0, 0, 0)
    if conditioned:
        header += struct.pack("<2H", 1, 0)
    model = struct.pack("<BBHIII", 1, 1, 0, 0, 0, 0)
    page_model = struct.pack("<HHhh", 0, 0, 0, 0)
    placement = struct.pack("<6HI", 1, 0, 0, 0, 0, 0, 0)
    cells = b"\x10\x00\xff\xff\x00\x00"
    conditions = struct.pack("<HHBB", 0, 1, 0, 0) if conditioned else b""
    tables = model + page_model + placement + cells + conditions
    page_at = len(header) + 8 + len(tables)
    pad = bytes(-page_at % 4)
    page_at += len(pad)
    page = struct.pack("<HHI", 8, 8 | (0x8000 if conditioned else 0), page_at)
    texels = b"\x01\x00" * 64
    data = header + page + tables + pad + texels
    if not conditioned:
        return data
    data += bytes(64)
    anim_at = len(data)
    run = struct.pack("<HHIHHII", 0, 1, 0, 1, 1, 0, 0)
    palette = bytes(32)
    live = struct.pack("<HHBBH", 0, 0, 0, 0, 0)
    return data + struct.pack("<HHII", 1, 1, 1, 64) + run + palette + live + texels + struct.pack("<I4s", anim_at, b"ANIM")


HARNESS = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include "voxel_building.h"
#include "voxel_grade.h"
#include "voxel_lighting.h"
#include "voxel_relief.h"

void VoxelGrade_Texels(uint16_t *texels, uint32_t count) { (void)texels; (void)count; }
int32_t VoxelWorld_GetMetatileId(int32_t x, int32_t y) { (void)x; (void)y; return 0; }
float VoxelRelief_CellLift(const VoxelMapInstance *m, int32_t x, int32_t y) { (void)m; (void)x; (void)y; abort(); }
float VoxelRelief_CellShift(const VoxelMapInstance *m, int32_t x, int32_t y) { (void)m; (void)x; (void)y; abort(); }
float VoxelBuilder_StretchZ(const VoxelBuilder *q, float z) { (void)q; (void)z; abort(); }
void VoxelBuilder_Quad(VoxelBuilder *q, const VoxelVertex *a, const VoxelVertex *b,
                      const VoxelVertex *c, const VoxelVertex *d)
{ (void)q; (void)a; (void)b; (void)c; (void)d; abort(); }
void VoxelBuilder_Tri(VoxelBuilder *q, const VoxelVertex *a, const VoxelVertex *b, const VoxelVertex *c)
{ (void)q; (void)a; (void)b; (void)c; abort(); }
void VoxelLighting_ModelTri(VoxelBuilder *q, const VoxelVertex *a, const VoxelVertex *b,
                            const VoxelVertex *c, float shade)
{ (void)q; (void)a; (void)b; (void)c; (void)shade; abort(); }

static const char *selected;

static FILE *OpenFixture(const char *path, const char *mode)
{
    (void)path;
    return fopen(selected, mode);
}

#define fopen OpenFixture
#include "voxel_building.c"
#undef fopen

int main(int argc, char **argv)
{
    uint16_t texel;
    uint8_t glow;
    assert(argc >= 7);
    for (int i = 1; i < argc; i++)
    {
        if (i == 2 || i >= argc - 2)
            VoxelBuildings_Shutdown();
        selected = argv[i];
        if (i == 1 || i == 2 || i >= argc - 2)
            assert(VoxelBuildings_Init());
        else
            assert(!VoxelBuildings_Init());
        if (i == 1)
            assert(VoxelBuildings_AnimRunCount() == 0);
        else if (i < argc - 2)
        {
            assert(VoxelBuildings_AnimRunCount() == 1);
            assert(VoxelBuildings_MaxTop() == 1.0f);
            assert(VoxelBuildings_ReadPage(0, 0, 1, &texel) && texel == 1);
            assert(VoxelBuildings_ReadPageWorker(0, 63, 1, &texel) && texel == 1);
            assert(VoxelBuildings_ReadGlowWorker(0, 0, 1, &glow) && glow == 0);
        }
        else
            assert(VoxelBuildings_AnimRunCount() > 0);
    }
    VoxelBuildings_Shutdown();
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    parser.add_argument("--localized", required=True, type=Path)
    args = parser.parse_args()
    valid = building_pack(9)
    bad_live = bytearray(valid)
    live_at = struct.unpack_from("<I", valid, len(valid) - 8)[0] + 12 + 20 + 32
    struct.pack_into("<H", bad_live, live_at, 64)
    bad_page = bytearray(valid)
    struct.pack_into("<I", bad_page, 32, len(valid) - 2)
    bad_condition = bytearray(valid)
    struct.pack_into("<H", bad_condition, 82, 1)
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        inputs = []
        for i, contents in enumerate((building_pack(8), valid, bad_live, bad_page, bad_condition)):
            file = work / f"{i}.vxb"
            file.write_bytes(contents)
            inputs.append(file)
        source.write_text(HARNESS, encoding="utf-8")
        subprocess.run(
            [args.cc, "-std=c99", "-DPORT_LOG(...)=", "-I", VOXEL,
             source, "-lm", "-o", binary], check=True,
        )
        subprocess.run(
            [binary, *inputs, ROOT / "assets/voxel/buildings.bin", args.localized.resolve()],
            cwd=work, check=True,
        )
    print("Buildings: VXB8, VXB9 with conditions/ANIM, malformed references, and the EN/ES packs passed.")


if __name__ == "__main__":
    main()

