#include <stdint.h>
#include "global.h"
#include "wild_encounter.h"
#include "constants/maps.h"
#include "constants/species.h"
#include "platform/vita_daynight.h"
#include "platform/vita_encounters.h"
#include "platform/vita_extras.h"

#define ENCOUNTER_RULE(route, slotIndex, expected, morning, day, night) \
    { \
        (uint8_t)MAP_GROUP(MAP_##route), \
        (uint8_t)MAP_NUM(MAP_##route), \
        (uint8_t)(slotIndex), \
        (uint16_t)SPECIES_##expected, \
        { (uint16_t)SPECIES_##morning, (uint16_t)SPECIES_##day, (uint16_t)SPECIES_##night } \
    }

static const VitaTimedEncounterRule sRules[] = {
    ENCOUNTER_RULE(METEOR_FALLS_B1F_2R, 3, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_B1F_2R, 5, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_B1F_2R, 7, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_1F_1R, 5, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_1F_1R, 6, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_1F_1R, 7, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_1F_2R, 3, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_1F_2R, 4, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_1F_2R, 5, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_1F_2R, 7, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_B1F_1R, 3, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_B1F_1R, 4, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_B1F_1R, 5, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_B1F_1R, 7, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_STEVENS_CAVE, 3, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_STEVENS_CAVE, 4, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_STEVENS_CAVE, 5, SOLROCK, SOLROCK, SOLROCK, LUNATONE),
    ENCOUNTER_RULE(METEOR_FALLS_STEVENS_CAVE, 7, SOLROCK, SOLROCK, SOLROCK, LUNATONE),

    // Route 101 (Altered: 20% + 20% + 10% + 5% = 55%)
    ENCOUNTER_RULE(ROUTE101, 0, WURMPLE,   TAILLOW,   WURMPLE,   HOOTHOOT),
    ENCOUNTER_RULE(ROUTE101, 1, POOCHYENA, LEDYBA,    POOCHYENA, POOCHYENA),
    ENCOUNTER_RULE(ROUTE101, 2, WURMPLE,   TAILLOW,   WURMPLE,   SPINARAK),
    ENCOUNTER_RULE(ROUTE101, 6, WURMPLE,   WURMPLE,   ZIGZAGOON, ODDISH),

    // Route 102 (Altered: 20% + 20% + 10% + 10% = 60%)
    ENCOUNTER_RULE(ROUTE102, 0, POOCHYENA, SURSKIT,   POOCHYENA, POOCHYENA),
    ENCOUNTER_RULE(ROUTE102, 1, WURMPLE,   TAILLOW,   WURMPLE,   ODDISH),
    ENCOUNTER_RULE(ROUTE102, 3, WURMPLE,   TAILLOW,   WURMPLE,   ZUBAT),
    ENCOUNTER_RULE(ROUTE102, 5, LOTAD,     LOTAD,     SEEDOT,    ODDISH),

    // Route 103 (Altered: 20% + 20% + 10% = 50%)
    ENCOUNTER_RULE(ROUTE103, 0, POOCHYENA, WINGULL,   POOCHYENA, HOOTHOOT),
    ENCOUNTER_RULE(ROUTE103, 1, POOCHYENA, POOCHYENA, ZIGZAGOON, POOCHYENA),
    ENCOUNTER_RULE(ROUTE103, 2, POOCHYENA, WINGULL,   ZIGZAGOON, ZUBAT),

    // Route 104 (Altered: 20% + 20% + 10% + 10% = 60%)
    ENCOUNTER_RULE(ROUTE104, 0, POOCHYENA, TAILLOW,   WINGULL,   POOCHYENA),
    ENCOUNTER_RULE(ROUTE104, 1, WURMPLE,   WURMPLE,   WURMPLE,   ZUBAT),
    ENCOUNTER_RULE(ROUTE104, 4, MARILL,    MARILL,    MARILL,    ODDISH),
    ENCOUNTER_RULE(ROUTE104, 5, POOCHYENA, TAILLOW,   WINGULL,   POOCHYENA),

    // Route 110
    ENCOUNTER_RULE(ROUTE110, 0, POOCHYENA, PLUSLE,    MINUN,     ODDISH),
    ENCOUNTER_RULE(ROUTE110, 3, ELECTRIKE, ELECTRIKE, ELECTRIKE, GLOOM),
    ENCOUNTER_RULE(ROUTE110, 7, GULPIN,    GULPIN,    GULPIN,    ZUBAT),

    // Route 116
    ENCOUNTER_RULE(ROUTE116, 0, POOCHYENA, TAILLOW,   POOCHYENA, POOCHYENA),
    ENCOUNTER_RULE(ROUTE116, 1, NINCADA,   NINCADA,   NINCADA,   ZUBAT),
    ENCOUNTER_RULE(ROUTE116, 4, NINCADA,   TAILLOW,   NINCADA,   POOCHYENA),
    ENCOUNTER_RULE(ROUTE116, 7, TAILLOW,   TAILLOW,   TAILLOW,   ZUBAT),

    // Route 117
    ENCOUNTER_RULE(ROUTE117, 0, POOCHYENA, MARILL,    POOCHYENA, VOLBEAT),
    ENCOUNTER_RULE(ROUTE117, 1, POOCHYENA, ILLUMISE,  POOCHYENA, ILLUMISE),
    ENCOUNTER_RULE(ROUTE117, 3, ODDISH,    MARILL,    ODDISH,    ODDISH),
    ENCOUNTER_RULE(ROUTE117, 7, ILLUMISE,  ROSELIA,   ROSELIA,   VOLBEAT),

    // Route 119
    ENCOUNTER_RULE(ROUTE119, 0, ZIGZAGOON, LINOONE,   ZIGZAGOON, ODDISH),
    ENCOUNTER_RULE(ROUTE119, 2, ZIGZAGOON, ZIGZAGOON, LINOONE,   GLOOM),
    ENCOUNTER_RULE(ROUTE119, 7, ODDISH,    TROPIUS,   ODDISH,    GLOOM),

    // Route 120
    ENCOUNTER_RULE(ROUTE120, 0, POOCHYENA, MARILL,    POOCHYENA, MIGHTYENA),
    ENCOUNTER_RULE(ROUTE120, 6, ODDISH,    MARILL,    ODDISH,    GLOOM),

    // Route 121
    ENCOUNTER_RULE(ROUTE121, 0, POOCHYENA, WINGULL,   POOCHYENA, SHUPPET),
    ENCOUNTER_RULE(ROUTE121, 3, SHUPPET,   ODDISH,    GLOOM,     SHUPPET),
    ENCOUNTER_RULE(ROUTE121, 9, WINGULL,   WINGULL,   WINGULL,   DUSKULL),

    // Route 123
    ENCOUNTER_RULE(ROUTE123, 0, POOCHYENA, WINGULL,   POOCHYENA, SHUPPET),
    ENCOUNTER_RULE(ROUTE123, 3, SHUPPET,   ODDISH,    GLOOM,     SHUPPET),
    ENCOUNTER_RULE(ROUTE123, 9, WINGULL,   WINGULL,   WINGULL,   DUSKULL),

    // Ruby and Sapphire species reintroduced by Emerald 3DS v0.6.0.
    ENCOUNTER_RULE(ROUTE102, 4, LOTAD, SURSKIT, LOTAD, LOTAD),
    ENCOUNTER_RULE(ROUTE114, 4, LOTAD, SURSKIT, LOTAD, LOTAD),
    ENCOUNTER_RULE(ROUTE114, 8, SEVIPER, ZANGOOSE, ZANGOOSE, SEVIPER),
    ENCOUNTER_RULE(ROUTE114, 9, SEVIPER, SEVIPER, ZANGOOSE, SEVIPER),
    ENCOUNTER_RULE(ROUTE114, 10, SEVIPER, SEVIPER, ZANGOOSE, SEVIPER),
    ENCOUNTER_RULE(ROUTE117, 4, MARILL, SURSKIT, MARILL, MARILL),
    ENCOUNTER_RULE(ROUTE120, 4, MARILL, SURSKIT, MARILL, MARILL),
    ENCOUNTER_RULE(MT_PYRE_EXTERIOR, 1, SHUPPET, MEDITITE, MEDITITE, SHUPPET),
    ENCOUNTER_RULE(MT_PYRE_EXTERIOR, 3, SHUPPET, MEDITITE, SHUPPET, DUSKULL),
    ENCOUNTER_RULE(VICTORY_ROAD_B1F, 3, LAIRON, MEDICHAM, LAIRON, LAIRON),
    ENCOUNTER_RULE(VICTORY_ROAD_B1F, 9, MAWILE, MEDITITE, MEDITITE, MAWILE),
    ENCOUNTER_RULE(VICTORY_ROAD_B2F, 3, LAIRON, MEDICHAM, MEDICHAM, LAIRON),
    ENCOUNTER_RULE(VICTORY_ROAD_B2F, 9, MAWILE, MEDICHAM, MAWILE, MAWILE),
    ENCOUNTER_RULE(SKY_PILLAR_1F, 5, BANETTE, BANETTE, BANETTE, DUSCLOPS),
    ENCOUNTER_RULE(SKY_PILLAR_3F, 5, BANETTE, BANETTE, BANETTE, DUSCLOPS),
    ENCOUNTER_RULE(SKY_PILLAR_5F, 5, BANETTE, BANETTE, BANETTE, DUSCLOPS),
};

// The encounter phases follow the day/night schedule the world shows: morning from sunrise until
// the sun is at its highest, day until nightfall, night until the next sunrise.
uint32_t VitaEncounters_Phase(const uint32_t seconds)
{
    const uint32_t minute = (seconds % 86400u) / 60u;

    if (minute >= VITA_DAYNIGHT_SUNRISE_MIN && minute < VITA_DAYNIGHT_NOON_START_MIN)
    {
        return VITA_TIME_MORNING;
    }
    return (minute >= VITA_DAYNIGHT_NOON_START_MIN && minute < VITA_DAYNIGHT_NIGHT_MIN)
        ? VITA_TIME_DAY : VITA_TIME_NIGHT;
}

uint16_t VitaEncounters_Resolve(const VitaTimedEncounterRule *const rules, const size_t count,
                                const uint32_t mapGroup, const uint32_t mapNum, const uint32_t slot,
                                const uint16_t original, const uint32_t phase)
{
    if (phase >= VITA_TIME_COUNT || rules == NULL)
    {
        return original;
    }

    for (size_t index = 0; index < count; ++index)
    {
        if (rules[index].mapGroup == mapGroup
         && rules[index].mapNum == mapNum
         && rules[index].slot == slot
         && rules[index].expectedSpecies == original)
        {
            return rules[index].species[phase];
        }
    }

    return original;
}

static bool TimedLandEnabled(const struct WildPokemonInfo *original)
{
    return original != NULL && original->wildPokemon != NULL
        && VitaExtras_GetFast(FAST_EXTRA_TIMED_ENCOUNTERS) == 1;
}

static bool FillTimedLand(const struct WildPokemonInfo *original, uint32_t mapGroup, uint32_t mapNum,
                          uint32_t phase, struct WildPokemonInfo *timed, struct WildPokemon *slots)
{
    bool changed = false;

    for (size_t index = 0; index < LAND_WILD_COUNT; index++)
    {
        slots[index] = original->wildPokemon[index];
        slots[index].species = VitaEncounters_Resolve(sRules, ARRAY_COUNT(sRules), mapGroup, mapNum,
                                                     (uint32_t)index, slots[index].species, phase);
        changed |= slots[index].species != original->wildPokemon[index].species;
    }
    *timed = *original;
    timed->wildPokemon = slots;
    return changed;
}

const struct WildPokemonInfo *VitaEncounters_LandPhase(const struct WildPokemonInfo *original,
                                                       uint32_t mapGroup, uint32_t mapNum, uint32_t phase)
{
    static struct WildPokemon slots[LAND_WILD_COUNT];
    static struct WildPokemonInfo timed;
    if (!TimedLandEnabled(original))
        return original;

    FillTimedLand(original, mapGroup, mapNum, phase, &timed, slots);
    return &timed;
}

const struct WildPokemonInfo *VitaEncounters_Land(const struct WildPokemonInfo *original,
                                                  uint32_t mapGroup, uint32_t mapNum)
{
    static struct WildPokemon slots[LAND_WILD_COUNT];
    static struct WildPokemonInfo timed;
    uint32_t seconds = 0, rate = 0;
    if (!TimedLandEnabled(original) || !VitaDayNight_Time(&seconds, &rate))
        return original;

    return FillTimedLand(original, mapGroup, mapNum, VitaEncounters_Phase(seconds), &timed, slots)
        ? &timed : original;
}
