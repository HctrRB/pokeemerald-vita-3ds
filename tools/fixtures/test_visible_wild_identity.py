"""Host fixture for the visible-encounter RNG and contact constructor."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

STUBS = r"""
#include <assert.h>
#include <stdint.h>
#include <string.h>

typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
#define TRUE 1
#define SPECIES_UNOWN 201
#define FAST_EXTRA_SHINY_ODDS 0
#define SHINY_ODDS 8
#define POKEMON_NAME_LENGTH 10
#define OT_ID_PLAYER_ID 0
#define OT_ID_RANDOM_NO_SHINY 1
#define OT_ID_PRESET 2
#define USE_RANDOM_IVS 32
#define MAX_IV_MASK 31u
#define ITEM_POKE_BALL 4
#define MAIL_NONE 255
#define HIHALF(x) ((x) >> 16)
#define LOHALF(x) ((x) & 0xFFFFu)

static u8 sUnknown;
static u32 sRandCount;
static u32 gRngValue;
static int shinyMode;
static int VitaExtras_GetFast(int option) { assert(option == FAST_EXTRA_SHINY_ODDS); return shinyMode; }

struct BoxPokemon { u32 pid, ot; u16 species; };
struct Pokemon { struct BoxPokemon box; u32 ivs, ivsAtStats; u8 level; };
static struct { u8 playerTrainerId[4], playerName[8], playerGender; } save;
static const typeof(save) *gSaveBlock2Ptr = &save;
static struct { u8 growthRate, friendship, abilities[2]; } gSpeciesInfo[2];
static u32 gExperienceTables[1][101];
static u8 gGameLanguage, gGameVersion;

static void ZeroBoxMonData(struct BoxPokemon *box) { memset(box, 0, sizeof(*box)); }
static void ZeroMonData(struct Pokemon *mon) { memset(mon, 0, sizeof(*mon)); }
static u16 CalculateBoxMonChecksum(struct BoxPokemon *box) { (void)box; return 0; }
static void EncryptBoxMon(struct BoxPokemon *box) { (void)box; }
static void GetSpeciesName(u8 *name, u16 species) { (void)species; name[0] = 0; }
static u32 GetCurrentRegionMapSectionId(void) { return 0; }
static void GiveBoxMonInitialMoveset(struct BoxPokemon *box) { (void)box; }
static void CalculateMonStats(struct Pokemon *mon) { mon->ivsAtStats = mon->ivs; }

static void SetBoxMonData(struct BoxPokemon *box, int field, const void *value)
{
    switch (field)
    {
        case MON_DATA_PERSONALITY: memcpy(&box->pid, value, sizeof(box->pid)); break;
        case MON_DATA_OT_ID: memcpy(&box->ot, value, sizeof(box->ot)); break;
        case MON_DATA_SPECIES: memcpy(&box->species, value, sizeof(box->species)); break;
        default: break;
    }
}

static void SetMonData(struct Pokemon *mon, int field, const void *value)
{
    switch (field)
    {
        case MON_DATA_IVS: memcpy(&mon->ivs, value, sizeof(mon->ivs)); break;
        case MON_DATA_LEVEL: memcpy(&mon->level, value, sizeof(mon->level)); break;
        default: break;
    }
}
"""

CASES = r"""
static void Verify(u16 seed, int mode, u32 basePid, u32 ivs, u32 state, u32 draws, int isShiny)
{
    const u32 ot = 0x12345678;
    struct Pokemon mon;
    u32 pid, resultIvs;

    SeedRng(seed);
    sRandCount = 0;
    shinyMode = mode;
    Pokemon_RollVisibleWild(1, ot, &pid, &resultIvs);
    assert(resultIvs == ivs && gRngValue == state && sRandCount == draws);
    assert((GET_SHINY_VALUE(ot, pid) < SHINY_ODDS) == isShiny);
    if (!isShiny || mode == 0)
        assert(pid == basePid);
    else
        assert(pid != basePid && pid % 25 == basePid % 25 && (u8)pid == (u8)basePid);

    CreateMonWithIVsPersonality(&mon, 1, 25, resultIvs, pid);
    assert(mon.box.pid == pid && mon.box.ot == ot && mon.box.species == 1 && mon.level == 25);
    assert(mon.ivs == ivs && mon.ivsAtStats == ivs);
    assert(gRngValue == state && sRandCount == draws);
}

int main(void)
{
    const u8 trainerId[] = {0x78, 0x56, 0x34, 0x12};
    memcpy(save.playerTrainerId, trainerId, sizeof(trainerId));
    Verify(1,    0, 0xac2141c6, 0x0fdbd2ee, 0x1fb75cf5, 4, 0);
    Verify(7394, 0, 0x85eec1a5, 0x04a90215, 0x0952e6e6, 4, 1);
    Verify(1,    4, 0xac2141c6, 0x0fdbd2ee, 0x79e39ac4, 5, 0);
    Verify(123,  4, 0x6d9e9a48, 0x07678eda, 0xc4c007d6, 5, 1);
    Verify(1,    5, 0xac2141c6, 0x0fdbd2ee, 0x1fb75cf5, 4, 1);
    return 0;
}
"""


def function(source, name):
    return re.search(rf"^(?:static )?\w+ {name}\([^\n]*\)\n\{{\n.*?^\}}", source, re.M | re.S)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cc", default=os.environ.get("CC", "cc"))
    args = parser.parse_args()
    pokemon = (ROOT / "src/pokemon.c").read_text(encoding="utf-8")
    random = (ROOT / "src/random.c").read_text(encoding="utf-8")
    random_macros = (ROOT / "include/random.h").read_text(encoding="utf-8")
    random_macros = "\n".join(line for line in random_macros.splitlines() if line.startswith("#define "))
    pokemon_header = (ROOT / "include/pokemon.h").read_text(encoding="utf-8")
    shiny_macros = pokemon_header.split("#define NUM_UNOWN_FORMS", 1)[1].split("extern u8 gPlayerPartyCount", 1)[0]
    game = "\n".join([
        function(random, "Random"),
        function(random, "SeedRng"),
        *(function(pokemon, name) for name in (
            "MakePersonalityShiny", "ApplyShinyOdds", "Pokemon_RollVisibleWild",
            "CreateBoxMon", "CreateMon", "CreateMonWithIVsPersonality",
        )),
    ])
    fields = sorted(set(re.findall(r"MON_DATA_[A-Z_]+", game)))
    field_enum = "enum { " + ", ".join(fields) + " };"
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        source = work / "fixture.c"
        binary = work / ("fixture.exe" if os.name == "nt" else "fixture")
        source.write_text("\n".join([
            field_enum, STUBS, random_macros, "#define NUM_UNOWN_FORMS" + shiny_macros, game, CASES,
        ]), encoding="utf-8")
        subprocess.run([args.cc, "-std=gnu99", "-Wall", "-Wextra", "-Werror", source, "-o", binary], check=True)
        subprocess.run([binary], check=True)
    print("Visible wild RNG: base, natural shiny, intermediate miss/hit and always-shiny vectors passed.")


if __name__ == "__main__":
    main()

