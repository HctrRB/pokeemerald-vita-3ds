"""Exercise the startup seed selector and legacy Trainer ID entry point."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def definition(source, signature):
    start = source.index(signature + "\n{")
    end = source.index("\n}", start) + len("\n}")
    return source[start:end]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    main_source = (ROOT / "src/main.c").read_text(encoding="utf-8")
    assert definition(main_source, "void AgbMain(void)").count("SeedStartupRng();") == 1
    platform = (ROOT / "src/platform/sdl2.c").read_text(encoding="utf-8")
    reset = definition(platform, "void SoftReset(u32 resetFlags)")
    assert "longjmp(" in reset and "SeedRng(" not in reset
    harness = """
#include <assert.h>
#include <string.h>
typedef unsigned short u16;
typedef unsigned int u32;
static u16 seed, sTrainerId;
static unsigned draws;
static u16 REG_TM1CNT_L, REG_TM1CNT_H;
static u32 minutes = 0x00454321;
static int fixed;
#ifdef PLATFORM_VITA
static int VitaExtras_Get(const char *key)
{
    assert(strcmp(key, "fixed_seed") == 0);
    return fixed;
}
#endif
#ifdef BUGFIX
static u32 RtcGetMinuteCount(void) { return minutes; }
#endif
static void SeedRng(u16 input) { seed = input; draws++; }
"""
    cases = """
int main(void)
{
    const u16 legacy = (u16)((minutes >> 16) ^ minutes);
    fixed = 1;
    SeedStartupRng();
    seed = 0x1234;
    SeedStartupRng();
#ifdef PLATFORM_VITA
    assert(draws == 2 && seed == 0);
#elif defined(BUGFIX)
    assert(draws == 2 && seed == legacy);
#else
    assert(draws == 0 && seed == 0x1234);
#endif
    fixed = 0;
    seed = 0x4321;
    draws = 0;
    SeedStartupRng();
#ifdef BUGFIX
    assert(draws == 1 && seed == legacy);
#else
    (void)legacy;
    assert(draws == 0 && seed == 0x4321);
#endif
    REG_TM1CNT_H = 1;
    REG_TM1CNT_L = 0xabcd;
    SeedRngAndSetTrainerId();
    assert(seed == 0xabcd && sTrainerId == 0xabcd && REG_TM1CNT_H == 0);
    return 0;
}
"""
    selected = definition(main_source, "static void SeedStartupRng(void)")
    rtc = definition(main_source, "static void SeedRngWithRtc(void)")
    trainer = definition(main_source, "void SeedRngAndSetTrainerId(void)")
    with tempfile.TemporaryDirectory() as work:
        source = Path(work) / "fixture.c"
        binary = Path(work) / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([harness, "#ifdef BUGFIX", rtc, "#endif", selected, trainer, cases]), encoding="utf-8")
        for flags in ([], ["-DBUGFIX"], ["-DPLATFORM_VITA"], ["-DPLATFORM_VITA", "-DBUGFIX"]):
            subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", *flags, source, "-o", binary], check=True)
            subprocess.run([binary], check=True)
    print("Startup RNG: fixed, legacy build modes, logical reset and Trainer ID passed.")


if __name__ == "__main__":
    main()

