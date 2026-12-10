"""Verify the Balanced EXP split and compatibility of persisted mode values."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

STUBS = r"""
#include <assert.h>
#include <stdint.h>
typedef uint8_t u8, bool8;
typedef uint16_t u16;
typedef uint32_t u32;
#define PARTY_SIZE 6
#define MAX_LEVEL 100
#define SPECIES_NONE 0
enum { MON_DATA_SPECIES, MON_DATA_IS_EGG, MON_DATA_HP, MON_DATA_LEVEL, MON_DATA_HELD_ITEM };
struct Pokemon { u16 fields[5]; };
static struct Pokemon gPlayerParty[PARTY_SIZE];
static const u32 gBitTable[PARTY_SIZE] = {1, 2, 4, 8, 16, 32};
static u16 GetMonData(const struct Pokemon *mon, unsigned field)
{
    assert(field != MON_DATA_HELD_ITEM);
    return mon->fields[field];
}
"""

CASES = r"""
int main(void)
{
    u16 fought, reserve;
    assert(Platform_NormalizeExpShare(0) == PLATFORM_EXP_SHARE_OFF);
    assert(Platform_NormalizeExpShare(1) == PLATFORM_EXP_SHARE_LEGACY);
    assert(Platform_NormalizeExpShare(2) == PLATFORM_EXP_SHARE_BALANCED);
    assert(Platform_NormalizeExpShare(3) == PLATFORM_EXP_SHARE_OFF);
    assert(Platform_NormalizeExpShare(UINT32_MAX) == PLATFORM_EXP_SHARE_OFF);
    gPlayerParty[0] = (struct Pokemon){{1, 0, 40, 50, 1}};
    gPlayerParty[1] = (struct Pokemon){{2, 0, 20, 40, 0}};
    gPlayerParty[2] = (struct Pokemon){{3, 0, 25, 30, 1}};
    gPlayerParty[3] = (struct Pokemon){{4, 0,  0, 25, 1}};
    gPlayerParty[4] = (struct Pokemon){{5, 1, 10,  1, 0}};
    gPlayerParty[5] = (struct Pokemon){{6, 0, 30, 100, 0}};
    assert(BalancedExpEligible(&gPlayerParty[0]));
    assert(BalancedExpEligible(&gPlayerParty[2]));
    assert(!BalancedExpEligible(&gPlayerParty[3]));
    assert(!BalancedExpEligible(&gPlayerParty[4]));
    assert(!BalancedExpEligible(&gPlayerParty[5]));
    SplitBalancedExp(600, 1 | 2 | 8 | 16 | 32, &fought, &reserve);
    assert(fought == 300 && reserve == 300);
    SplitBalancedExp(599, 1, &fought, &reserve);
    assert(fought == 599 && reserve == 149);
    SplitBalancedExp(1, 1, &fought, &reserve);
    assert(fought == 1 && reserve == 1);
    SplitBalancedExp(12, 0, &fought, &reserve);
    assert(fought == 0 && reserve == 2);
    SplitBalancedExp(12, 7, &fought, &reserve);
    assert(fought == 4 && reserve == 0);
    gPlayerParty[0].fields[MON_DATA_SPECIES] = SPECIES_NONE;
    assert(!BalancedExpEligible(&gPlayerParty[0]));
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    command = (ROOT / "src/battle_script_commands.c").read_text(encoding="utf-8")
    config = (ROOT / "include/platform.h").read_text(encoding="utf-8")
    normalize = config[config.index("enum PlatformExpShareMode\n{"):config.index("u8 Platform_GetSetting(")]
    split = command[command.index("static bool8 BalancedExpEligible("):command.index("static void Cmd_getexp(void)\n{")]
    award = command[command.index("static void Cmd_getexp(void)\n{"):]
    award = award[:award.index("\n}") + 2]
    assert award.count("Platform_GetSetting(PLATFORM_SETTING_EXP_SHARE)") == 1
    assert "gBattleMoveDamage = participated ? *exp : gExpShareExp;" in award
    assert "FAST_EXTRA_EXP_CATCH" in award
    with tempfile.TemporaryDirectory() as work:
        source = Path(work) / "fixture.c"
        binary = Path(work) / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([STUBS, normalize, split, CASES]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", source, "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Balanced EXP: legacy mode range, participant/reserve split and award exclusions passed.")


if __name__ == "__main__":
    main()

