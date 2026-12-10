"""Check wild pursuit timing, movement and the existing single-contact battle gate."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

STUBS = r"""
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
typedef uint8_t bool8, u8;
typedef uint16_t u16;
typedef uint32_t u32;
typedef int8_t s8;
typedef int16_t s16;
#define TRUE 1
#define FALSE 0
#define VW_NONE 64
#define VW_ABS(a) ((a) < 0 ? -(a) : (a))
#define ARRAY_COUNT(a) (sizeof(a) / sizeof((a)[0]))
#define SE_PIN 1
static struct VisibleWild sVisible[VW_POOL_MAX];
static const struct { s16 width, height; } gBackupMapLayout = {80, 80};
static unsigned alerts, battles, rngCalls;
static s16 blockedX = -1;
static void PlaySE(int sound) { assert(sound == SE_PIN); alerts++; }
static u16 Random(void) { rngCalls++; return 0; }
static bool8 VisibleTileFits(s16 x, s16 y, bool8 water) { (void)y; (void)water; return x != blockedX; }
static struct VisibleWild *VisibleAt(s16 x, s16 y, const struct VisibleWild *v)
{ (void)x; (void)y; (void)v; return NULL; }
static void VisibleRemove(struct VisibleWild *v) { v->active = FALSE; }
static void VisibleStartBattle(struct VisibleWild *v) { VisibleRemove(v); battles++; }
static bool8 IsWildLevelAllowedByRepel(u8 level) { return level > 0; }
static void VisibleScaleStep(struct VisibleWild *v) { (void)v; }
static void VisibleSparkle(struct VisibleWild *v) { (void)v; }
static void VisiblePlace(struct VisibleWild *v) { (void)v; }
"""

CASES = r"""
static struct VisibleWild Spawn(void)
{
    return (struct VisibleWild){.active = TRUE, .level = 5, .personality = 4, .x = 10, .y = 10};
}

int main(void)
{
    struct VisibleWild wild = Spawn();
    VisibleUpdateChase(&wild, 2, 15, 10, FALSE, TRUE);
    assert(!wild.chaseFrames && alerts == 0);
    VisibleUpdateChase(&wild, 1, 14, 10, FALSE, TRUE);
    assert(!wild.chaseFrames && alerts == 0);
    wild.personality = 6;
    VisibleUpdateChase(&wild, 1, 14, 10, FALSE, TRUE);
    assert(wild.chaseFrames == VW_CHASE_FRAMES && wild.noticeFrames == VW_NOTICE_FRAMES && alerts == 1);
    VisibleUpdateChase(&wild, 1, 16, 10, FALSE, TRUE);
    assert(wild.chaseFrames == VW_CHASE_FRAMES - 1 && alerts == 1);
    VisibleUpdateChase(&wild, 1, 19, 10, FALSE, TRUE);
    assert(!wild.chaseFrames && wild.chaseSpent);
    VisibleUpdateChase(&wild, 2, 11, 10, FALSE, TRUE);
    assert(!wild.chaseFrames && alerts == 1);

    wild = Spawn();
    VisibleUpdateChase(&wild, 2, 12, 10, FALSE, TRUE);
    for (unsigned i = 0; i < VW_NOTICE_FRAMES; ++i)
        VisibleUpdateChase(&wild, 2, 12, 10, FALSE, TRUE);
    blockedX = 11;
    VisibleMove(&wild, 12, 11, 13, 11, FALSE, FALSE);
    assert(wild.progress == 1 && wild.dx == 0 && wild.dy == 1);
    for (unsigned i = 0; i < 16; ++i)
        VisibleMove(&wild, 12, 11, 13, 11, FALSE, FALSE);
    assert(wild.y == 11 && !wild.progress);
    wild.chaseFrames = 1;
    VisibleUpdateChase(&wild, 2, 12, 11, FALSE, TRUE);
    assert(wild.chaseSpent && !wild.chaseFrames && rngCalls == 0);
    blockedX = -1;

    wild = Spawn();
    wild.chaseFrames = 20;
    wild.idle = VW_ATTACK_MARK;
    VisibleUpdateChase(&wild, 0, 11, 10, FALSE, TRUE);
    assert(!wild.chaseFrames && !wild.idle);
    wild.chaseFrames = 20;
    wild.idle = VW_ATTACK_MARK;
    VisibleUpdateChase(&wild, 2, 11, 10, FALSE, FALSE);
    assert(!wild.chaseFrames && !wild.idle);
    assert(!VisibleTryStep(&wild, 1, 0, 11, 10, 10, 10, FALSE, FALSE) && !wild.idle);
    assert(VisibleTryStep(&wild, 1, 0, 11, 10, 10, 10, FALSE, TRUE) && wild.idle == VW_ATTACK_MARK);

    sVisible[0] = wild;
    sVisible[1] = wild;
    assert(VisibleUpdateActive(11, 10, 10, 10, FALSE, TRUE, TRUE, 2));
    assert(battles == 1 && !sVisible[0].active && sVisible[1].active);
    assert(!VisibleUpdateActive(11, 10, 10, 10, FALSE, FALSE, FALSE, 2) && battles == 1);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    source = (ROOT / "src/wild_encounter.c").read_text(encoding="utf-8")
    fields = source[source.index("struct VisibleWild\n{"):source.index("struct VisibleCoord\n{")]
    constants = [line for line in source.splitlines() if line.startswith(
        ("#define VW_NOTICE_", "#define VW_CHASE_", "#define VW_POOL_MAX ", "#define VW_FORGET_MAP ", "#define VW_ATTACK_MARK ")
    )]
    cancel = source[source.index("static void VisibleCancelChase("):source.index("static void VisibleDropSprite(")]
    chase = source[source.index("static void VisibleUpdateChase("):source.index("void VisibleWild_CameraShift(")]
    active = source[source.index("static bool8 VisibleUpdateActive("):source.index("static void VisibleRespawnTick(")]
    with tempfile.TemporaryDirectory() as work:
        source_file = Path(work) / "fixture.c"
        binary = Path(work) / ("fixture.exe" if os.name == "nt" else "fixture")
        source_file.write_text("\n".join(["#include <stdint.h>", "typedef uint8_t bool8, u8;",
                                         "typedef int8_t s8;", "typedef uint16_t u16;",
                                         "typedef int16_t s16;", "typedef uint32_t u32;",
                                         *constants, fields, STUBS, cancel, chase, active, CASES]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", source_file, "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Wild pursuit: eligibility, notice, leash, timeout, locks, terrain and single battle passed.")


if __name__ == "__main__":
    main()

