"""Host fixture for shared field and PokéNav encounter phases."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

STUBS = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>

typedef uint8_t u8;
typedef uint8_t bool8;
typedef uint16_t u16;
typedef int16_t s16;
#include "constants/maps.h"
#include "constants/species.h"
#include "wild_encounter.h"
#include "platform/vita_encounters.h"

#define ARRAY_COUNT(a) (sizeof(a) / sizeof((a)[0]))
#define FAST_EXTRA_TIMED_ENCOUNTERS 0
#define VITA_DAYNIGHT_SUNRISE_MIN (7u * 60u)
#define VITA_DAYNIGHT_NOON_START_MIN (12u * 60u)
#define VITA_DAYNIGHT_NIGHT_MIN (21u * 60u)
static unsigned seconds = 9u * 3600u;
static bool timed = true, rtc = true;
static int VitaExtras_GetFast(int option) { assert(option == FAST_EXTRA_TIMED_ENCOUNTERS); return timed; }
static bool VitaDayNight_Time(unsigned *sec, unsigned *rate) { *sec = seconds; *rate = 1; return rtc; }
"""

CASES = r"""
int main(void)
{
    struct WildPokemon slots[LAND_WILD_COUNT] = {
        {2, 4, SPECIES_WURMPLE}, {2, 3, SPECIES_POOCHYENA}
    };
    const struct WildPokemonInfo original = {20, slots};
    const uint32_t g101 = MAP_GROUP(MAP_ROUTE101), m101 = MAP_NUM(MAP_ROUTE101);
    const uint32_t g102 = MAP_GROUP(MAP_ROUTE102), m102 = MAP_NUM(MAP_ROUTE102);

    const struct WildPokemonInfo *field = VitaEncounters_Land(&original, g101, m101);
    assert(field->wildPokemon[0].species == SPECIES_TAILLOW && field->wildPokemon[0].minLevel == 2);
    const struct WildPokemonInfo *nav = VitaEncounters_LandPhase(&original, g101, m101, VITA_TIME_NIGHT);
    assert(nav != field && nav->wildPokemon[0].species == SPECIES_HOOTHOOT);
    assert(field->wildPokemon[0].species == SPECIES_TAILLOW);

    slots[0].species = SPECIES_POOCHYENA;
    nav = VitaEncounters_LandPhase(&original, g102, m102, VITA_TIME_MORNING);
    assert(nav->wildPokemon[0].species == SPECIES_SURSKIT);
    nav = VitaEncounters_LandPhase(&original, g101, m101, VITA_TIME_NIGHT);
    assert(nav->wildPokemon[0].species == SPECIES_POOCHYENA);

    const struct {
        unsigned map, slot, phase;
        uint16_t original, replacement;
    } restored[] = {
        {MAP_METEOR_FALLS_B1F_2R, 3, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_B1F_2R, 5, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_B1F_2R, 7, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_1F_1R, 5, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_1F_1R, 6, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_1F_1R, 7, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_1F_2R, 3, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_1F_2R, 4, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_1F_2R, 5, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_1F_2R, 7, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_B1F_1R, 3, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_B1F_1R, 4, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_B1F_1R, 5, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_B1F_1R, 7, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_STEVENS_CAVE, 3, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_STEVENS_CAVE, 4, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_STEVENS_CAVE, 5, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_METEOR_FALLS_STEVENS_CAVE, 7, VITA_TIME_NIGHT, SPECIES_SOLROCK, SPECIES_LUNATONE},
        {MAP_ROUTE114, 8, VITA_TIME_DAY, SPECIES_SEVIPER, SPECIES_ZANGOOSE},
        {MAP_MT_PYRE_EXTERIOR, 1, VITA_TIME_MORNING, SPECIES_SHUPPET, SPECIES_MEDITITE},
        {MAP_VICTORY_ROAD_B1F, 3, VITA_TIME_MORNING, SPECIES_LAIRON, SPECIES_MEDICHAM},
        {MAP_SKY_PILLAR_5F, 5, VITA_TIME_NIGHT, SPECIES_BANETTE, SPECIES_DUSCLOPS},
    };
    for (unsigned i = 0; i < ARRAY_COUNT(restored); ++i)
    {
        const unsigned slot = restored[i].slot;
        const unsigned group = MAP_GROUP(restored[i].map), map = MAP_NUM(restored[i].map);
        slots[slot] = (struct WildPokemon){24, 27, restored[i].original};
        nav = VitaEncounters_LandPhase(&original, group, map, restored[i].phase);
        assert(nav->wildPokemon[slot].species == restored[i].replacement);
        assert(nav->wildPokemon[slot].minLevel == 24 && nav->wildPokemon[slot].maxLevel == 27);
        assert(nav->encounterRate == original.encounterRate);
        slots[slot].species = SPECIES_NONE;
        nav = VitaEncounters_LandPhase(&original, group, map, restored[i].phase);
        assert(nav->wildPokemon[slot].species == SPECIES_NONE);
    }

    timed = false;
    assert(VitaEncounters_LandPhase(&original, g101, m101, VITA_TIME_NIGHT) == &original);
    assert(VitaEncounters_Land(&original, g101, m101) == &original);
    timed = true;
    rtc = false;
    assert(VitaEncounters_Land(&original, g101, m101) == &original);

    assert(VitaEncounters_Phase(21u * 3600u - 1) == VITA_TIME_DAY);
    assert(VitaEncounters_Phase(21u * 3600u) == VITA_TIME_NIGHT);
    assert(VitaEncounters_Phase(24u * 3600u) == VITA_TIME_NIGHT);
    assert(VitaEncounters_Phase(31u * 3600u) == VITA_TIME_MORNING);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    production = (ROOT / "src/platform/vita/vita_encounters.c").read_text(encoding="utf-8")
    production = production[production.index("#define ENCOUNTER_RULE"):]
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([STUBS, production, CASES]), encoding="utf-8")
        subprocess.run(
            [args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", "-I", ROOT / "include", source, "-o", binary],
            check=True,
        )
        subprocess.run([binary], check=True)
    print("Timed encounters: selected phase, live phase, consecutive maps and day rollover passed.")


if __name__ == "__main__":
    main()

