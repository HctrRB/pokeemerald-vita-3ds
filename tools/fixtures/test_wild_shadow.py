"""Host fixture for visible-wild shadow receivers and projected silhouettes."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

STUBS = r"""
#include <assert.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>

#define VOXEL_SPRITE_COLUMNS 4
#define VOXEL_SPRITE_SLOT_DIM 32
#define VOXEL_SPRITE_ATLAS_W 128
#define VOXEL_SPRITE_ATLAS_H 128
#define VOXEL_PIXELS_PER_TILE 16.0f
#define VOXEL_CAST_SHADOW_ALPHA 0.36f
#define VOXEL_CAST_SHADOW_LIFT 0.03f
#define VOXEL_CAST_SHADOW_LIT 0.70f
#define VOXEL_SUN_DX 0.25f
#define VOXEL_SUN_DZ 0.25f

typedef struct { bool indoor; } VoxelMapInstance;
typedef struct { uint32_t width, atlasWidth; int32_t rows; } VoxelSpriteSlot;
typedef struct { float x, y, z, u, v, shade; } VoxelVertex;
typedef struct { unsigned count; VoxelVertex points[4]; } VoxelBuilder;
static struct { float strength; } gVoxelSun = {1};
static VoxelMapInstance upper, lower;
static int32_t waterTile = -1, deckTile = -1;
static bool outdoor = true;

static VoxelMapInstance *VoxelWorld_GetInstanceAt(int32_t x, int32_t z)
{ (void)z; return x < 5 ? &upper : &lower; }
static bool VoxelBuildings_HasDeckAt(const VoxelMapInstance *inst, float x, float z)
{ (void)inst; (void)z; return floorf(x) == deckTile; }
static bool MetatileBehavior_IsSurfableWaterOrUnderwater(int behavior) { return behavior == 1; }
static int VoxelWorld_GetMetatileBehavior(int32_t x, int32_t z) { (void)z; return x == waterTile; }
static bool VoxelWorld_IsVisibleReflectiveSurface(int32_t x, int32_t z) { (void)x; (void)z; return false; }
static bool VitaGame_IsOutdoor(void) { return outdoor; }
static float VoxelRelief_LiftAt(float x, float z) { (void)z; return x < 5 ? 2 : 0; }
static float VoxelRelief_ShiftAt(float x, float z) { return VoxelRelief_LiftAt(x, z); }
static int32_t VisibleRows(const VoxelSpriteSlot *slot) { return slot->rows; }

static void VoxelBuilder_Quad(VoxelBuilder *builder, const VoxelVertex *a, const VoxelVertex *b,
                              const VoxelVertex *c, const VoxelVertex *d)
{
    builder->points[0] = *a;
    builder->points[1] = *b;
    builder->points[2] = *c;
    builder->points[3] = *d;
    builder->count += 6;
}
"""

CASES = r"""
int main(void)
{
    ActorShadowReceiver receiver;
    VoxelBuilder shadows = {0};
    const VoxelSpriteSlot sprite = {.width = 16, .atlasWidth = 16, .rows = 12};

    assert(ResolveWildShadowReceiver(false, 2.5f, 4.5f, &receiver) && receiver.ground == &upper);
    EmitCastShadow(&shadows, &sprite, 0, 2, 4, 1, 0, 1, 1, 0.5f, 0.5f, &receiver);
    assert(shadows.count == 6);
    assert(fabsf(shadows.points[0].y - 2.03f) < 0.001f);
    assert(fabsf(shadows.points[0].x - 2.375f) < 0.001f);
    assert(fabsf(shadows.points[1].x - 2.875f) < 0.001f);
    assert(fabsf(shadows.points[0].v - (1.0f - 12.0f / 128.0f)) < 0.001f);

    assert(ResolveWildShadowReceiver(false, 7.5f, 4.5f, &receiver) && receiver.ground == &lower);
    EmitCastShadow(&shadows, &sprite, 0, 7, 4, 1, 0, 1, 1, 0, 1, &receiver);
    assert(shadows.count == 12 && fabsf(shadows.points[0].y - 0.03f) < 0.001f);
    assert(ResolveWildShadowReceiver(false, 4.5f, 4.5f, &receiver));
    EmitCastShadow(&shadows, &sprite, 0, 4, 4, 1, 0, 1, 1, 0, 1, &receiver);
    assert(shadows.count == 12);

    deckTile = 7;
    assert(!ResolveWildShadowReceiver(false, 7.5f, 4.5f, &receiver));
    waterTile = 6;
    assert(!ResolveWildShadowReceiver(false, 6.5f, 4.5f, &receiver));
    assert(!ResolveWildShadowReceiver(true, 2.5f, 4.5f, &receiver));
    outdoor = false;
    assert(!ResolveWildShadowReceiver(false, 2.5f, 4.5f, &receiver));
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    entities = (ROOT / "src/platform/voxel/voxel_entities.c").read_text(encoding="utf-8")
    start = entities.rindex("typedef struct", 0, entities.index("} ActorShadowReceiver;"))
    end = entities.index("\n/*\n * The shadow of something", start)
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([STUBS, entities[start:end], CASES]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", source, "-lm", "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Wild shadow receivers: independent heights, jump offset, scale and ambiguous surfaces passed.")


if __name__ == "__main__":
    main()

