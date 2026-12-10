"""Check visible wild respawn margins, timing and sprite contention."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

STUBS = """
#include <assert.h>
#include <stdint.h>
typedef uint8_t bool8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef int16_t s16;
#define TRUE 1
#define FALSE 0
#define HEADER_NONE 0xffff
#define VW_ABS(a) ((a) < 0 ? -(a) : (a))
#define VISIBLE_MOST() 4
#define FAST_EXTRA_VOXEL_3D 1

struct ObjectEvent { struct { s16 x, y; } currentCoords; } gObjectEvents[1];
struct { u16 objectEventId; } gPlayerAvatar;
struct VisibleWild { u16 level; } entity;
static u16 sVisibleRetry, sVisibleSpawnTimer, sVisibleTargetCount = 1;
static bool8 sWildEncountersDisabled, voxel, repel, paletteFull, waterTile, gotWater, occupied, poolFull;
static s16 spawnedX, spawnedY, nextX, nextY;
static unsigned draws, active, sprites, materialized, rustles;
static unsigned VisibleActiveCount(void) { return active; }
static unsigned VisibleSpriteCount(void) { return sprites; }
static int VitaExtras_GetFast(int option) { assert(option == FAST_EXTRA_VOXEL_3D); return voxel; }
static u16 Random(void) { return draws++ % 2 == 0 ? nextX : nextY; }
static struct VisibleWild *VisibleAllocEntity(void) { return poolFull ? 0 : &entity; }
static struct VisibleWild *VisibleAt(s16 x, s16 y, void *unused)
{ (void)x; (void)y; (void)unused; return occupied ? &entity : 0; }
static int MapGridGetMetatileBehaviorAt(s16 x, s16 y) { (void)x; (void)y; return waterTile; }
static int MetatileBehavior_IsWaterWildEncounter(int b) { return b; }
static bool8 VisibleTileFits(s16 x, s16 y, bool8 water) { (void)x; (void)y; return water == waterTile; }
static bool8 VisibleInitMon(struct VisibleWild *v, u16 header, s16 x, s16 y, bool8 water, int delay)
{ assert(v == &entity && header == 2 && delay > 0); active++; spawnedX = x; spawnedY = y; gotWater = water; return TRUE; }
static bool8 IsWildLevelAllowedByRepel(u16 level) { (void)level; return !repel; }
static bool8 VisibleMakeSprite(struct VisibleWild *v, int grow)
{ assert(v == &entity && grow > 0); materialized++; return !paletteFull; }
static void VisibleRustle(struct VisibleWild *v) { assert(v == &entity); rustles++; }
"""

CASES = """
int main(void)
{
    assert(!VisibleRespawnOffsetFits(2, 2, FALSE) && VisibleRespawnOffsetFits(-3, 0, FALSE));
    assert(!VisibleRespawnOffsetFits(9, -11, TRUE) && VisibleRespawnOffsetFits(-10, 0, TRUE));
    assert(VisibleRespawnOffsetFits(0, -12, TRUE) && VisibleRespawnOffsetFits(0, 6, TRUE));

    voxel = TRUE;
    nextX = VW_VIEW_X + 1;
    nextY = VW_VIEW_NORTH;
    assert(!VisibleTrySpawn(2) && draws == 2 * VW_TRIES && !active);
    nextX = VW_VIEW_X + VW_3D_SPAWN_X;
    waterTile = TRUE;
    paletteFull = TRUE;
    VisibleRespawnTick(2, TRUE, TRUE, 100);
    assert(active == 1 && materialized == 1 && rustles == 0 && gotWater);
    assert(spawnedX == VW_3D_SPAWN_X && spawnedY == 0);
    assert(sVisibleRetry == VW_SPRITE_RETRY && sVisibleSpawnTimer == 60);

    active = sVisibleSpawnTimer = 0;
    VisibleRespawnTick(2, TRUE, TRUE, 100);
    assert(materialized == 1 && active == 0);
    sVisibleRetry = 0;
    VisibleRespawnTick(2, FALSE, TRUE, 100);
    VisibleRespawnTick(2, TRUE, FALSE, 100);
    VisibleRespawnTick(HEADER_NONE, TRUE, TRUE, 100);
    VisibleRespawnTick(2, TRUE, TRUE, 0);
    sWildEncountersDisabled = TRUE;
    VisibleRespawnTick(2, TRUE, TRUE, 100);
    sWildEncountersDisabled = FALSE;
    assert(active == 0 && materialized == 1);

    occupied = TRUE;
    assert(!VisibleTrySpawn(2));
    occupied = FALSE;
    poolFull = TRUE;
    assert(!VisibleTrySpawn(2));
    poolFull = FALSE;
    repel = TRUE;
    assert(VisibleTrySpawn(2) && materialized == 1);
    repel = FALSE;
    sprites = VISIBLE_MOST();
    assert(VisibleTrySpawn(2) && materialized == 1);
    sprites = 0;
    paletteFull = FALSE;
    assert(VisibleTrySpawn(2) && materialized == 2 && rustles == 1);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    wild = (ROOT / "src/wild_encounter.c").read_text(encoding="utf-8")
    defines = [line for line in wild.splitlines() if line.startswith(
        ("#define VW_NEAREST ", "#define VW_VIEW_", "#define VW_GROW ", "#define VW_TRIES ",
         "#define VW_SPRITE_RETRY ", "#define VW_3D_SPAWN_")
    )]
    spawn = wild[wild.index("static bool8 VisibleRespawnOffsetFits("):wild.index("static void VisiblePrefetch(")]
    tick = wild[wild.index("static void VisibleRespawnTick("):wild.index("void VisibleWild_Update(void)\n{")]
    with tempfile.TemporaryDirectory() as work:
        source = Path(work) / "fixture.c"
        binary = Path(work) / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([STUBS, *defines, spawn, tick, CASES]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", "-DPLATFORM_VITA",
                        source, "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Visible respawns: presentation margins, encounter guards and materialization backoff passed.")


if __name__ == "__main__":
    main()

