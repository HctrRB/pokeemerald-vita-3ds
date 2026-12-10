"""Verify the PokéNav encounter filter before the list cap, across methods and phases."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

STUBS = r"""
#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#define SPECIES_NONE 0
#define NUM_SPECIES 500
#define NATIONAL_DEX_COUNT 386
#define FLAG_GET_CAUGHT 1
#define MAPSEC_NONE 100
#define MAP_GROUP(v) (v)
#define MAP_UNDEFINED 255
#define LAND_WILD_COUNT 12
#define WATER_WILD_COUNT 5
#define ROCK_WILD_COUNT 5
#define FISH_WILD_COUNT 10
enum {UI_WILD_GRASS, UI_WILD_SURF, UI_WILD_FISH, UI_WILD_ROCK};
typedef struct { uint16_t species; uint8_t minLv, maxLv, rod; } UiWild;
struct WildPokemon { uint8_t minLevel, maxLevel; uint16_t species; };
struct WildPokemonInfo { const struct WildPokemon *wildPokemon; };
struct MapHeader { uint16_t regionMapSectionId; };
struct WildPokemonHeader {
    uint8_t mapGroup, mapNum;
    const struct WildPokemonInfo *landMonsInfo, *waterMonsInfo, *rockSmashMonsInfo, *fishingMonsInfo;
};
static struct WildPokemon land[3][LAND_WILD_COUNT], night[LAND_WILD_COUNT], fish[FISH_WILD_COUNT];
static struct WildPokemonInfo landInfo[3] = {{land[0]}, {land[1]}, {land[2]}};
static struct WildPokemonInfo nightInfo = {night}, fishInfo = {fish};
static struct WildPokemonHeader gWildMonHeaders[] = {
    {0, 0, &landInfo[0], NULL, NULL, NULL},
    {0, 1, &landInfo[1], NULL, NULL, NULL},
    {0, 2, &landInfo[2], &fishInfo, &fishInfo, &fishInfo},
    {1, 0, &landInfo[0], NULL, NULL, NULL},
    {MAP_UNDEFINED, 0, NULL, NULL, NULL, NULL},
};
static uint16_t SpeciesToNationalPokedexNum(uint16_t species) { return species - 100; }
static bool GetSetPokedexFlag(uint16_t national, unsigned flag)
{ assert(national > 0 && national <= NATIONAL_DEX_COUNT && flag == FLAG_GET_CAUGHT); return national < 25; }
static const struct MapHeader *Overworld_GetMapHeaderByGroupAndId(uint8_t group, uint8_t map)
{ (void)map; static const struct MapHeader headers[2] = {{3}, {4}}; return &headers[group]; }
static uint16_t CorrectSpecialMapSecId(uint16_t section) { return section; }
static const struct WildPokemonInfo *VitaEncounters_LandPhase(const struct WildPokemonInfo *base,
                                        uint8_t group, uint8_t map, unsigned phase)
{ return group == 0 && map == 2 && phase == 2 ? &nightInfo : base; }
"""

CASES = r"""
int main(void)
{
    UiWild result[24];
    for (unsigned i = 0; i < 24; ++i)
        land[i / 12][i % 12] = (struct WildPokemon){2, 6, 101 + i};
    land[2][0] = (struct WildPokemon){4, 8, 125};
    land[2][1] = (struct WildPokemon){2, 10, 125};
    night[0] = (struct WildPokemon){10, 12, 126};
    fish[1] = (struct WildPokemon){8, 20, 127};
    fish[2] = (struct WildPokemon){25, 30, 128};
    fish[5] = (struct WildPokemon){31, 35, 127};

    assert(UiGame_Wild(3, UI_WILD_GRASS, 0, 0, false, result, 24) == 24);
    assert(result[23].species == 124);
    assert(UiGame_Wild(3, UI_WILD_GRASS, 0, 0, true, result, 24) == 1);
    assert(result[0].species == 125 && result[0].minLv == 2 && result[0].maxLv == 10);
    assert(UiGame_Wild(3, UI_WILD_GRASS, 2, 0, true, result, 24) == 1 && result[0].species == 126);
    assert(UiGame_Wild(3, UI_WILD_FISH, 0, 0, true, result, 24) == 3 && result[2].rod == 3);
    assert(UiGame_Wild(3, UI_WILD_FISH, 0, 2, true, result, 24) == 1 && result[0].species == 128);
    assert(UiGame_Wild(3, UI_WILD_SURF, 0, 0, true, result, 24) == 2);
    assert(UiGame_Wild(4, UI_WILD_GRASS, 2, 0, true, result, 24) == 0);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    nav = (ROOT / "src/platform/ui/ui_game_nav.c").read_text(encoding="utf-8")
    push = nav[nav.index("static int32_t Push("):nav.index("bool UiGame_TimedEncounters(")]
    encounter = nav[nav.index("int32_t UiGame_Wild("):nav.index("void UiGame_SpeciesName(")]
    with tempfile.TemporaryDirectory() as work:
        source = Path(work) / "fixture.c"
        binary = Path(work) / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([STUBS, push, encounter, CASES]), encoding="utf-8")
        subprocess.run([args.cc, "-std=c99", "-Wall", "-Wextra", "-Werror", source, "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("PokéNav: national caught flags, pre-cap filtering, phase, rod and regional focus passed.")


if __name__ == "__main__":
    main()

