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

typedef struct { bool indoor; } VoxelMapInstance;
typedef struct { uint32_t width, atlasWidth; int32_t rows; } VoxelSpriteSlot;
typedef struct { float x, y, z, u, v, shade; } VoxelVertex;
typedef struct { unsigned count; VoxelVertex points[4]; } VoxelBuilder;
typedef struct { float dx, dz, strength; } VoxelActorShadowLight;
static const VoxelActorShadowLight sun = {0.25f, 0.25f, 1.0f};
static VoxelMapInstance upper, lower;
static int32_t waterTile = -1, deckTile = -1;
static bool outdoor = true;

static VoxelMapInstance *VoxelWorld_GetInstanceAt(int32_t x, int32_t z)
{ (void)z; return x < 5 ? &upper : &lower; }
static bool VoxelBuildings_HasDeckAt(const VoxelMapInstance *inst, float x, float z)
{ (void)inst; (void)z; return floorf(x) == deckTile; }
static uint32_t level;
static uint32_t VoxelWorld_GetElevation(int x, int z) { (void)x; (void)z; return level; }
static bool VoxelBuildings_DeckAt(const VoxelMapInstance *inst, float x, float z, uint32_t e, float *lift)
{
    (void)inst; (void)z;
    if (e != 5 || floorf(x) != 8) return false;
    *lift = 1.5f;
    return true;
}
static const int16_t *VoxelRelief_Under(const VoxelMapInstance *inst, int x, int z, int *t, int *w)
{
    (void)inst; (void)z; (void)t; (void)w;
    static const int16_t below[25];
    return x == 9 ? below : NULL;
}
static float VoxelRelief_DeckOffset(const VoxelMapInstance *inst, float x, float z, uint32_t e)
{ (void)inst; (void)z; return floorf(x) == 9 && e == 3 ? -2.0f : 0.0f; }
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

CLOCK_CASES = r"""
static void TestActorClock(void)
{
    const VoxelActorShadowLight solar = {0.25f, 0.55f, 1.0f};
    const uint32_t sunrise = VITA_DAYNIGHT_SUNRISE_MIN * 60000u;
    const uint32_t sunset = VITA_DAYNIGHT_NIGHT_MIN * 60000u;
    const uint32_t clocks[] = {sunrise - 1000, sunrise, sunrise + 1000, 12u * 3600000u,
                               sunset - 1000, sunset, sunset + 1000,
                               VITA_DAYNIGHT_DAY_MS - 1, VITA_DAYNIGHT_DAY_MS};
    VoxelActorShadowLight last = solar;
    for (unsigned i = 0; i < sizeof(clocks) / sizeof(clocks[0]); ++i)
    {
        VitaDayNightState dayNight = {.timeMs = clocks[i], .active = true};
        dayNight.sunPath = VitaDayNight_SunPathAt(clocks[i]);
        dayNight.moonPath = VitaDayNight_MoonPathAt(clocks[i]);
        const VoxelActorShadowLight current = ActorShadowLightForFrame(solar, &dayNight, true);
        if (i <= 2 || (i >= 4 && i <= 6))
            assert(current.strength >= 0.0f && current.strength < 0.001f);
        if (i == 3)
            assert(current.strength == solar.strength && current.dz == solar.dz);
        if (i >= 7)
        {
            assert(current.strength > 0.0f && current.strength < solar.strength);
            assert(current.dx == dayNight.moonPath.dx && current.dz == -dayNight.moonPath.dz);
            if (i == 8)
                assert(fabsf(last.dx - current.dx) < 0.001f && fabsf(last.strength - current.strength) < 0.001f);
        }
        const VoxelActorShadowLight indoor = ActorShadowLightForFrame(solar, &dayNight, false);
        assert(indoor.dx == solar.dx && indoor.strength == solar.strength);
        dayNight.active = false;
        const VoxelActorShadowLight disabled = ActorShadowLightForFrame(solar, &dayNight, true);
        assert(disabled.dx == solar.dx && disabled.strength == solar.strength);
        last = current;
    }
}
"""


CASES = r"""
int main(void)
{
    TestActorClock();
    level = 5;
    assert(WildDeck(8.5f, 4.5f, 3) == 1.5f);
    assert(WildDeck(7.5f, 4.5f, 5) == 0.0f);
    level = 15;
    assert(WildDeck(9.5f, 4.5f, 3) == -2.0f);
    assert(WildDeck(9.5f, 4.5f, 5) == 0.0f);
    assert(!IsActorShadowGround(&lower, 9, 4));
    ActorShadowReceiver receiver;
    VoxelBuilder shadows = {0};
    const VoxelSpriteSlot sprite = {.width = 16, .atlasWidth = 16, .rows = 12};

    assert(ResolveWildShadowReceiver(false, 2.5f, 4.5f, &receiver) && receiver.ground == &upper);
    EmitCastShadow(&shadows, &sun, &sprite, 0, 2, 4, 1, 0, 1, 1, 0.5f, 0.5f, &receiver);
    assert(shadows.count == 6);
    assert(fabsf(shadows.points[0].y - 2.03f) < 0.001f);
    assert(fabsf(shadows.points[0].x - 2.375f) < 0.001f);
    assert(fabsf(shadows.points[1].x - 2.875f) < 0.001f);
    assert(fabsf(shadows.points[0].v - (1.0f - 12.0f / 128.0f)) < 0.001f);

    assert(ResolveWildShadowReceiver(false, 7.5f, 4.5f, &receiver) && receiver.ground == &lower);
    EmitCastShadow(&shadows, &sun, &sprite, 0, 7, 4, 1, 0, 1, 1, 0, 1, &receiver);
    assert(shadows.count == 12 && fabsf(shadows.points[0].y - 0.03f) < 0.001f);
    assert(ResolveWildShadowReceiver(false, 4.5f, 4.5f, &receiver));
    EmitCastShadow(&shadows, &sun, &sprite, 0, 4, 4, 1, 0, 1, 1, 0, 1, &receiver);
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
    day_night = (ROOT / "src/platform/vita/vita_daynight.c").read_text(encoding="utf-8")
    angles = day_night[day_night.index("static float SunAngle("):day_night.index("// Shadows change in")]
    paths = day_night[day_night.index("VitaDayNightPath VitaDayNight_SunPathAt("):]
    paths = paths[:paths.index("\n}", paths.index("VitaDayNightPath VitaDayNight_MoonPathAt(")) + 2]
    renderer = (ROOT / "src/platform/voxel/voxel_renderer.c").read_text(encoding="utf-8")
    select = renderer[renderer.index("static VoxelActorShadowLight ActorShadowLightForFrame("):
                      renderer.index("static void Frame_EmitEntities(")]
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([
            STUBS, '#include "platform/vita_daynight.h"', '#define PI_F 3.141592654f',
            angles, paths, select, CLOCK_CASES, entities[start:end], CASES,
        ]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", "-I", ROOT / "include", source, "-lm", "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Wild shadow receivers: independent heights, jump offset, scale, ambiguous surfaces, twilight and midnight passed.")


if __name__ == "__main__":
    main()

