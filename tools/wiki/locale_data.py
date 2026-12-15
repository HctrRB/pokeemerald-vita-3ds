"""Bilingual EN/ES lookup tables and deterministic formatting helpers for the Emerald Vita Wiki."""

from __future__ import annotations

import re
import unicodedata


TYPES: dict[str, dict[str, str]] = {
    "TYPE_NORMAL": {"id": "normal", "en": "Normal", "es": "Normal"},
    "TYPE_FIGHTING": {"id": "fighting", "en": "Fighting", "es": "Lucha"},
    "TYPE_FLYING": {"id": "flying", "en": "Flying", "es": "Volador"},
    "TYPE_POISON": {"id": "poison", "en": "Poison", "es": "Veneno"},
    "TYPE_GROUND": {"id": "ground", "en": "Ground", "es": "Tierra"},
    "TYPE_ROCK": {"id": "rock", "en": "Rock", "es": "Roca"},
    "TYPE_BUG": {"id": "bug", "en": "Bug", "es": "Bicho"},
    "TYPE_GHOST": {"id": "ghost", "en": "Ghost", "es": "Fantasma"},
    "TYPE_STEEL": {"id": "steel", "en": "Steel", "es": "Acero"},
    "TYPE_FIRE": {"id": "fire", "en": "Fire", "es": "Fuego"},
    "TYPE_WATER": {"id": "water", "en": "Water", "es": "Agua"},
    "TYPE_GRASS": {"id": "grass", "en": "Grass", "es": "Planta"},
    "TYPE_ELECTRIC": {"id": "electric", "en": "Electric", "es": "Eléctrico"},
    "TYPE_PSYCHIC": {"id": "psychic", "en": "Psychic", "es": "Psíquico"},
    "TYPE_ICE": {"id": "ice", "en": "Ice", "es": "Hielo"},
    "TYPE_DRAGON": {"id": "dragon", "en": "Dragon", "es": "Dragón"},
    "TYPE_DARK": {"id": "dark", "en": "Dark", "es": "Siniestro"},
}


ABILITIES_I18N: dict[str, dict[str, str]] = {
    "ABILITY_STENCH": {"en": "Stench", "es": "Hedor"},
    "ABILITY_DRIZZLE": {"en": "Drizzle", "es": "Llovizna"},
    "ABILITY_SPEED_BOOST": {"en": "Speed Boost", "es": "Impulso"},
    "ABILITY_BATTLE_ARMOR": {"en": "Battle Armor", "es": "Armadura Batalla"},
    "ABILITY_STURDY": {"en": "Sturdy", "es": "Robustez"},
    "ABILITY_DAMP": {"en": "Damp", "es": "Humedad"},
    "ABILITY_LIMBER": {"en": "Limber", "es": "Flexibilidad"},
    "ABILITY_SAND_VEIL": {"en": "Sand Veil", "es": "Velo Arena"},
    "ABILITY_STATIC": {"en": "Static", "es": "Electricidad Estática"},
    "ABILITY_VOLT_ABSORB": {"en": "Volt Absorb", "es": "Absorbe Electricidad"},
    "ABILITY_WATER_ABSORB": {"en": "Water Absorb", "es": "Absorbe Agua"},
    "ABILITY_OBLIVIOUS": {"en": "Oblivious", "es": "Despiste"},
    "ABILITY_CLOUD_NINE": {"en": "Cloud Nine", "es": "Aclimatación"},
    "ABILITY_COMPOUND_EYES": {"en": "Compound Eyes", "es": "Ojo Compuesto"},
    "ABILITY_INSOMNIA": {"en": "Insomnia", "es": "Insomnio"},
    "ABILITY_COLOR_CHANGE": {"en": "Color Change", "es": "Cambio Color"},
    "ABILITY_IMMUNITY": {"en": "Immunity", "es": "Inmunidad"},
    "ABILITY_FLASH_FIRE": {"en": "Flash Fire", "es": "Absorbe Fuego"},
    "ABILITY_SHIELD_DUST": {"en": "Shield Dust", "es": "Polvo Escudo"},
    "ABILITY_OWN_TEMPO": {"en": "Own Tempo", "es": "Ritmo Propio"},
    "ABILITY_SUCTION_CUPS": {"en": "Suction Cups", "es": "Ventosas"},
    "ABILITY_INTIMIDATE": {"en": "Intimidate", "es": "Intimidación"},
    "ABILITY_SHADOW_TAG": {"en": "Shadow Tag", "es": "Sombra Trampa"},
    "ABILITY_ROUGH_SKIN": {"en": "Rough Skin", "es": "Piel Tosca"},
    "ABILITY_WONDER_GUARD": {"en": "Wonder Guard", "es": "Superguarda"},
    "ABILITY_LEVITATE": {"en": "Levitate", "es": "Levitación"},
    "ABILITY_EFFECT_SPORE": {"en": "Effect Spore", "es": "Efecto Espora"},
    "ABILITY_SYNCHRONIZE": {"en": "Synchronize", "es": "Sincronía"},
    "ABILITY_CLEAR_BODY": {"en": "Clear Body", "es": "Cuerpo Puro"},
    "ABILITY_NATURAL_CURE": {"en": "Natural Cure", "es": "Cura Natural"},
    "ABILITY_LIGHTNING_ROD": {"en": "Lightning Rod", "es": "Pararrayos"},
    "ABILITY_SERENE_GRACE": {"en": "Serene Grace", "es": "Dicha"},
    "ABILITY_SWIFT_SWIM": {"en": "Swift Swim", "es": "Nado Rápido"},
    "ABILITY_CHLOROPHYLL": {"en": "Chlorophyll", "es": "Clorofila"},
    "ABILITY_ILLUMINATE": {"en": "Illuminate", "es": "Iluminación"},
    "ABILITY_TRACE": {"en": "Trace", "es": "Rastro"},
    "ABILITY_HUGE_POWER": {"en": "Huge Power", "es": "Potencia"},
    "ABILITY_POISON_POINT": {"en": "Poison Point", "es": "Punto Tóxico"},
    "ABILITY_INNER_FOCUS": {"en": "Inner Focus", "es": "Fuerza Mental"},
    "ABILITY_MAGMA_ARMOR": {"en": "Magma Armor", "es": "Escudo Magma"},
    "ABILITY_WATER_VEIL": {"en": "Water Veil", "es": "Velo Agua"},
    "ABILITY_MAGNET_PULL": {"en": "Magnet Pull", "es": "Imán"},
    "ABILITY_SOUNDPROOF": {"en": "Soundproof", "es": "Insonorizar"},
    "ABILITY_RAIN_DISH": {"en": "Rain Dish", "es": "Cura Lluvia"},
    "ABILITY_SAND_STREAM": {"en": "Sand Stream", "es": "Chorro Arena"},
    "ABILITY_PRESSURE": {"en": "Pressure", "es": "Presión"},
    "ABILITY_THICK_FAT": {"en": "Thick Fat", "es": "Sebo"},
    "ABILITY_EARLY_BIRD": {"en": "Early Bird", "es": "Madrugar"},
    "ABILITY_FLAME_BODY": {"en": "Flame Body", "es": "Cuerpo Llama"},
    "ABILITY_RUN_AWAY": {"en": "Run Away", "es": "Fuga"},
    "ABILITY_KEEN_EYE": {"en": "Keen Eye", "es": "Vista Lince"},
    "ABILITY_HYPER_CUTTER": {"en": "Hyper Cutter", "es": "Corte Fuerte"},
    "ABILITY_PICKUP": {"en": "Pickup", "es": "Recogida"},
    "ABILITY_TRUANT": {"en": "Truant", "es": "Ausente"},
    "ABILITY_HUSTLE": {"en": "Hustle", "es": "Entusiasmo"},
    "ABILITY_CUTE_CHARM": {"en": "Cute Charm", "es": "Gran Encanto"},
    "ABILITY_PLUS": {"en": "Plus", "es": "Más"},
    "ABILITY_MINUS": {"en": "Minus", "es": "Menos"},
    "ABILITY_FORECAST": {"en": "Forecast", "es": "Predicción"},
    "ABILITY_STICKY_HOLD": {"en": "Sticky Hold", "es": "Viscosidad"},
    "ABILITY_SHED_SKIN": {"en": "Shed Skin", "es": "Mudar"},
    "ABILITY_GUTS": {"en": "Guts", "es": "Agallas"},
    "ABILITY_MARVEL_SCALE": {"en": "Marvel Scale", "es": "Escama Especial"},
    "ABILITY_LIQUID_OOZE": {"en": "Liquid Ooze", "es": "Lodo Líquido"},
    "ABILITY_OVERGROW": {"en": "Overgrow", "es": "Espesura"},
    "ABILITY_BLAZE": {"en": "Blaze", "es": "Mar Llamas"},
    "ABILITY_TORRENT": {"en": "Torrent", "es": "Torrente"},
    "ABILITY_SWARM": {"en": "Swarm", "es": "Enjambre"},
    "ABILITY_ROCK_HEAD": {"en": "Rock Head", "es": "Cabeza Roca"},
    "ABILITY_DROUGHT": {"en": "Drought", "es": "Sequía"},
    "ABILITY_ARENA_TRAP": {"en": "Arena Trap", "es": "Trampa Arena"},
    "ABILITY_VITAL_SPIRIT": {"en": "Vital Spirit", "es": "Espíritu Vital"},
    "ABILITY_WHITE_SMOKE": {"en": "White Smoke", "es": "Humo Blanco"},
    "ABILITY_PURE_POWER": {"en": "Pure Power", "es": "Energía Pura"},
    "ABILITY_SHELL_ARMOR": {"en": "Shell Armor", "es": "Caparazón"},
    "ABILITY_CACOPHONY": {"en": "Cacophony", "es": "Cacofonía"},
    "ABILITY_AIR_LOCK": {"en": "Air Lock", "es": "Bucle Aire"},
}


EVO_ITEMS: dict[str, dict[str, str]] = {
    "ITEM_FIRE_STONE": {"id": "fire-stone", "en": "Fire Stone", "es": "Piedra Fuego"},
    "ITEM_WATER_STONE": {"id": "water-stone", "en": "Water Stone", "es": "Piedra Agua"},
    "ITEM_THUNDER_STONE": {"id": "thunderstone", "en": "Thunderstone", "es": "Piedra Trueno"},
    "ITEM_LEAF_STONE": {"id": "leaf-stone", "en": "Leaf Stone", "es": "Piedra Hoja"},
    "ITEM_MOON_STONE": {"id": "moon-stone", "en": "Moon Stone", "es": "Piedra Lunar"},
    "ITEM_SUN_STONE": {"id": "sun-stone", "en": "Sun Stone", "es": "Piedra Solar"},
    "ITEM_KINGS_ROCK": {"id": "kings-rock", "en": "King's Rock", "es": "Roca del Rey"},
    "ITEM_METAL_COAT": {"id": "metal-coat", "en": "Metal Coat", "es": "Revestimiento Metálico"},
    "ITEM_DRAGON_SCALE": {"id": "dragon-scale", "en": "Dragon Scale", "es": "Escama Dragón"},
    "ITEM_UP_GRADE": {"id": "up-grade", "en": "Up-Grade", "es": "Mejora"},
    "ITEM_DEEP_SEA_TOOTH": {"id": "deep-sea-tooth", "en": "DeepSeaTooth", "es": "Diente Marino"},
    "ITEM_DEEP_SEA_SCALE": {"id": "deep-sea-scale", "en": "DeepSeaScale", "es": "Escama Marina"},
}


MAPSEC_META: dict[str, dict[str, str]] = {
    "MAPSEC_DEWFORD_TOWN": {"slug": "dewford-town", "category": "town", "en": "Dewford Town", "es": "Pueblo Azuliza"},
    "MAPSEC_PACIFIDLOG_TOWN": {"slug": "pacifidlog-town", "category": "town", "en": "Pacifidlog Town", "es": "Pueblo Oromar"},
    "MAPSEC_PETALBURG_CITY": {"slug": "petalburg-city", "category": "town", "en": "Petalburg City", "es": "Ciudad Petalia"},
    "MAPSEC_SLATEPORT_CITY": {"slug": "slateport-city", "category": "town", "en": "Slateport City", "es": "Ciudad Portual"},
    "MAPSEC_LILYCOVE_CITY": {"slug": "lilycove-city", "category": "town", "en": "Lilycove City", "es": "Ciudad Calagua"},
    "MAPSEC_MOSSDEEP_CITY": {"slug": "mossdeep-city", "category": "town", "en": "Mossdeep City", "es": "Ciudad Algaria"},
    "MAPSEC_SOOTOPOLIS_CITY": {"slug": "sootopolis-city", "category": "town", "en": "Sootopolis City", "es": "Ciudad Arrecípolis"},
    "MAPSEC_EVER_GRANDE_CITY": {"slug": "ever-grande-city", "category": "town", "en": "Ever Grande City", "es": "Ciudad Colosalia"},
    "MAPSEC_PETALBURG_WOODS": {"slug": "petalburg-woods", "category": "dungeon", "en": "Petalburg Woods", "es": "Bosque Petalia"},
    "MAPSEC_RUSTURF_TUNNEL": {"slug": "rusturf-tunnel", "category": "dungeon", "en": "Rusturf Tunnel", "es": "Túnel Fervergal"},
    "MAPSEC_GRANITE_CAVE": {"slug": "granite-cave", "category": "dungeon", "en": "Granite Cave", "es": "Cueva Granito"},
    "MAPSEC_FIERY_PATH": {"slug": "fiery-path", "category": "dungeon", "en": "Fiery Path", "es": "Senda Ígnea"},
    "MAPSEC_JAGGED_PASS": {"slug": "jagged-pass", "category": "dungeon", "en": "Jagged Pass", "es": "Desfiladero"},
    "MAPSEC_METEOR_FALLS": {"slug": "meteor-falls", "category": "dungeon", "en": "Meteor Falls", "es": "Cascada Meteoro"},
    "MAPSEC_MT_PYRE": {"slug": "mt-pyre", "category": "dungeon", "en": "Mt. Pyre", "es": "Monte Pírico"},
    "MAPSEC_SAFARI_ZONE": {"slug": "safari-zone", "category": "dungeon", "en": "Safari Zone", "es": "Zona Safari"},
    "MAPSEC_SHOAL_CAVE": {"slug": "shoal-cave", "category": "dungeon", "en": "Shoal Cave", "es": "Cueva Cardumen"},
    "MAPSEC_NEW_MAUVILLE": {"slug": "new-mauville", "category": "dungeon", "en": "New Mauville", "es": "Malvalanova"},
    "MAPSEC_ABANDONED_SHIP": {"slug": "abandoned-ship", "category": "dungeon", "en": "Abandoned Ship", "es": "Nao Abandonada"},
    "MAPSEC_MAGMA_HIDEOUT": {"slug": "magma-hideout", "category": "dungeon", "en": "Magma Hideout", "es": "Guarida Magma"},
    "MAPSEC_SEAFLOOR_CAVERN": {"slug": "seafloor-cavern", "category": "dungeon", "en": "Seafloor Cavern", "es": "Caverna Abisal"},
    "MAPSEC_CAVE_OF_ORIGIN": {"slug": "cave-of-origin", "category": "dungeon", "en": "Cave of Origin", "es": "Cueva Ancestral"},
    "MAPSEC_VICTORY_ROAD": {"slug": "victory-road", "category": "dungeon", "en": "Victory Road", "es": "Calle Victoria"},
    "MAPSEC_SKY_PILLAR": {"slug": "sky-pillar", "category": "dungeon", "en": "Sky Pillar", "es": "Pilar Celeste"},
    "MAPSEC_MIRAGE_TOWER": {"slug": "mirage-tower", "category": "dungeon", "en": "Mirage Tower", "es": "Torre Espejismo"},
    "MAPSEC_DESERT_UNDERPASS": {"slug": "desert-underpass", "category": "dungeon", "en": "Desert Underpass", "es": "Gruta Desértica"},
    "MAPSEC_ARTISAN_CAVE": {"slug": "artisan-cave", "category": "dungeon", "en": "Artisan Cave", "es": "Cueva Taller"},
    "MAPSEC_ALTERING_CAVE": {"slug": "altering-cave", "category": "dungeon", "en": "Altering Cave", "es": "Cueva Cambiante"},
    "MAPSEC_UNDERWATER_124": {"slug": "underwater-route124", "category": "underwater", "en": "Underwater (Route 124)", "es": "Bajo el agua (Ruta 124)"},
    "MAPSEC_UNDERWATER_126": {"slug": "underwater-route126", "category": "underwater", "en": "Underwater (Route 126)", "es": "Bajo el agua (Ruta 126)"},
    # Reference landmarks that appear in CorrectSpecialMapSecId or event map links:
    "MAPSEC_LITTLEROOT_TOWN": {"slug": "littleroot-town", "category": "town", "en": "Littleroot Town", "es": "Villa Raíz"},
    "MAPSEC_OLDALE_TOWN": {"slug": "oldale-town", "category": "town", "en": "Oldale Town", "es": "Pueblo Escaso"},
    "MAPSEC_LAVARIDGE_TOWN": {"slug": "lavaridge-town", "category": "town", "en": "Lavaridge Town", "es": "Pueblo Lavacalda"},
    "MAPSEC_FALLARBOR_TOWN": {"slug": "fallarbor-town", "category": "town", "en": "Fallarbor Town", "es": "Pueblo Pardal"},
    "MAPSEC_VERDANTURF_TOWN": {"slug": "verdanturf-town", "category": "town", "en": "Verdanturf Town", "es": "Pueblo Verdegal"},
    "MAPSEC_MAUVILLE_CITY": {"slug": "mauville-city", "category": "town", "en": "Mauville City", "es": "Ciudad Malvalona"},
    "MAPSEC_RUSTBORO_CITY": {"slug": "rustboro-city", "category": "town", "en": "Rustboro City", "es": "Ciudad Férrica"},
    "MAPSEC_FORTREE_CITY": {"slug": "fortree-city", "category": "town", "en": "Fortree City", "es": "Ciudad Arborada"},
    "MAPSEC_TRAINER_HILL": {"slug": "trainer-hill", "category": "dungeon", "en": "Trainer Hill", "es": "Colina Desafío"},
    "MAPSEC_AQUA_HIDEOUT": {"slug": "aqua-hideout", "category": "dungeon", "en": "Aqua Hideout", "es": "Guarida Aqua"},
    "MAPSEC_SOUTHERN_ISLAND": {"slug": "southern-island", "category": "dungeon", "en": "Southern Island", "es": "Isla del Sur"},
    "MAPSEC_NAVEL_ROCK": {"slug": "navel-rock", "category": "dungeon", "en": "Navel Rock", "es": "Roca Ombligo"},
    "MAPSEC_BIRTH_ISLAND": {"slug": "birth-island", "category": "dungeon", "en": "Birth Island", "es": "Isla Origen"},
    "MAPSEC_FARAWAY_ISLAND": {"slug": "faraway-island", "category": "dungeon", "en": "Faraway Island", "es": "Isla Suprema"},
}

for _route_num in range(101, 135):
    MAPSEC_META[f"MAPSEC_ROUTE_{_route_num}"] = {
        "slug": f"route{_route_num}",
        "category": "route",
        "en": f"Route {_route_num}",
        "es": f"Ruta {_route_num}",
    }


SUBMAP_LABELS: dict[str, dict[str, str]] = {
    "gAbandonedShip_HiddenFloorCorridors": {"en": "Hidden Floor Corridors", "es": "Pasillos planta oculta"},
    "gAbandonedShip_Rooms_B1F": {"en": "B1F Rooms", "es": "Camarotes S1"},
    "gAlteringCave1": {"en": "Set 1 (Default)", "es": "Grupo 1 (Por defecto)"},
    "gAlteringCave2": {"en": "Set 2 (Mystery Gift)", "es": "Grupo 2 (Regalo Misterioso)"},
    "gAlteringCave3": {"en": "Set 3 (Mystery Gift)", "es": "Grupo 3 (Regalo Misterioso)"},
    "gAlteringCave4": {"en": "Set 4 (Mystery Gift)", "es": "Grupo 4 (Regalo Misterioso)"},
    "gAlteringCave5": {"en": "Set 5 (Mystery Gift)", "es": "Grupo 5 (Regalo Misterioso)"},
    "gAlteringCave6": {"en": "Set 6 (Mystery Gift)", "es": "Grupo 6 (Regalo Misterioso)"},
    "gAlteringCave7": {"en": "Set 7 (Mystery Gift)", "es": "Grupo 7 (Regalo Misterioso)"},
    "gAlteringCave8": {"en": "Set 8 (Mystery Gift)", "es": "Grupo 8 (Regalo Misterioso)"},
    "gAlteringCave9": {"en": "Set 9 (Mystery Gift)", "es": "Grupo 9 (Regalo Misterioso)"},
    "gArtisanCave_1F": {"en": "1F", "es": "Planta 1"},
    "gArtisanCave_B1F": {"en": "B1F", "es": "Sótano 1"},
    "gCaveOfOrigin_Entrance": {"en": "Entrance", "es": "Entrada"},
    "gCaveOfOrigin_1F": {"en": "1F", "es": "Planta 1"},
    "gGraniteCave_1F": {"en": "1F", "es": "Planta 1"},
    "gGraniteCave_B1F": {"en": "B1F", "es": "Sótano 1"},
    "gGraniteCave_B2F": {"en": "B2F", "es": "Sótano 2"},
    "gGraniteCave_StevensRoom": {"en": "Steven's Room", "es": "Sala de Máximo"},
    "gMagmaHideout_1F": {"en": "1F", "es": "Planta 1"},
    "gMagmaHideout_2F_1R": {"en": "2F · Room 1", "es": "Planta 2 · Sala 1"},
    "gMagmaHideout_2F_2R": {"en": "2F · Room 2", "es": "Planta 2 · Sala 2"},
    "gMagmaHideout_2F_3R": {"en": "2F · Room 3", "es": "Planta 2 · Sala 3"},
    "gMagmaHideout_3F_1R": {"en": "3F · Room 1", "es": "Planta 3 · Sala 1"},
    "gMagmaHideout_3F_2R": {"en": "3F · Room 2", "es": "Planta 3 · Sala 2"},
    "gMagmaHideout_3F_3R": {"en": "3F · Room 3", "es": "Planta 3 · Sala 3"},
    "gMagmaHideout_4F": {"en": "4F", "es": "Planta 4"},
    "gMeteorFalls_1F_1R": {"en": "1F · Room 1", "es": "Planta 1 · Sala 1"},
    "gMeteorFalls_1F_2R": {"en": "1F · Room 2", "es": "Planta 1 · Sala 2"},
    "gMeteorFalls_B1F_1R": {"en": "B1F · Room 1", "es": "Sótano 1 · Sala 1"},
    "gMeteorFalls_B1F_2R": {"en": "B1F · Room 2", "es": "Sótano 1 · Sala 2"},
    "gMeteorFalls_StevensCave": {"en": "Steven's Cave", "es": "Cueva de Máximo"},
    "gMirageTower_1F": {"en": "1F", "es": "Planta 1"},
    "gMirageTower_2F": {"en": "2F", "es": "Planta 2"},
    "gMirageTower_3F": {"en": "3F", "es": "Planta 3"},
    "gMirageTower_4F": {"en": "4F", "es": "Planta 4"},
    "gMtPyre_1F": {"en": "1F", "es": "Planta 1"},
    "gMtPyre_2F": {"en": "2F", "es": "Planta 2"},
    "gMtPyre_3F": {"en": "3F", "es": "Planta 3"},
    "gMtPyre_4F": {"en": "4F", "es": "Planta 4"},
    "gMtPyre_5F": {"en": "5F", "es": "Planta 5"},
    "gMtPyre_6F": {"en": "6F", "es": "Planta 6"},
    "gMtPyre_Exterior": {"en": "Exterior", "es": "Exterior"},
    "gMtPyre_Summit": {"en": "Summit", "es": "Cima"},
    "gNewMauville_Entrance": {"en": "Entrance", "es": "Entrada"},
    "gNewMauville_Inside": {"en": "Interior", "es": "Interior"},
    "gSafariZone_South": {"en": "South Area", "es": "Zona Sur"},
    "gSafariZone_Southwest": {"en": "Southwest Area (Surf/Fish)", "es": "Zona Suroeste (Surf/Pesca)"},
    "gSafariZone_North": {"en": "North Area", "es": "Zona Norte"},
    "gSafariZone_Northwest": {"en": "Northwest Area (Extension)", "es": "Zona Noroeste (Ampliación)"},
    "gSafariZone_Southeast": {"en": "Southeast Area (Postgame Extension)", "es": "Zona Sureste (Ampliación postliga)"},
    "gSafariZone_Northeast": {"en": "Northeast Area (Postgame Extension)", "es": "Zona Noreste (Ampliación postliga)"},
    "gSeafloorCavern_Entrance": {"en": "Entrance", "es": "Entrada"},
    "gSeafloorCavern_Room1": {"en": "Room 1", "es": "Sala 1"},
    "gSeafloorCavern_Room2": {"en": "Room 2", "es": "Sala 2"},
    "gSeafloorCavern_Room3": {"en": "Room 3", "es": "Sala 3"},
    "gSeafloorCavern_Room4": {"en": "Room 4", "es": "Sala 4"},
    "gSeafloorCavern_Room5": {"en": "Room 5", "es": "Sala 5"},
    "gSeafloorCavern_Room6": {"en": "Room 6", "es": "Sala 6"},
    "gSeafloorCavern_Room7": {"en": "Room 7", "es": "Sala 7"},
    "gSeafloorCavern_Room8": {"en": "Room 8", "es": "Sala 8"},
    "gShoalCave_LowTideEntranceRoom": {"en": "Low Tide · Entrance Room", "es": "Marea baja · Sala de entrada"},
    "gShoalCave_LowTideInnerRoom": {"en": "Low Tide · Inner Room", "es": "Marea baja · Sala interior"},
    "gShoalCave_LowTideLowerRoom": {"en": "Low Tide · Lower Room", "es": "Marea baja · Sala inferior"},
    "gShoalCave_LowTideStairsRoom": {"en": "Low Tide · Stairs Room", "es": "Marea baja · Sala de escaleras"},
    "gShoalCave_LowTideIceRoom": {"en": "Low Tide · Ice Room", "es": "Marea baja · Sala de hielo"},
    "gSkyPillar_1F": {"en": "1F", "es": "Planta 1"},
    "gSkyPillar_3F": {"en": "3F", "es": "Planta 3"},
    "gSkyPillar_5F": {"en": "5F", "es": "Planta 5"},
    "gVictoryRoad_1F": {"en": "1F", "es": "Planta 1"},
    "gVictoryRoad_B1F": {"en": "B1F", "es": "Sótano 1"},
    "gVictoryRoad_B2F": {"en": "B2F", "es": "Sótano 2"},
}


_SPECIES_NAME_OVERRIDES: dict[str, str] = {
    "SPECIES_NIDORAN_F": "Nidoran♀",
    "SPECIES_NIDORAN_M": "Nidoran♂",
    "SPECIES_FARFETCHD": "Farfetch'd",
    "SPECIES_MR_MIME": "Mr. Mime",
    "SPECIES_PORYGON2": "Porygon2",
    "SPECIES_HO_OH": "Ho-Oh",
}


def format_species_name(species_const: str, raw_name: str) -> str:
    """Return canonical display name for a Pokémon species."""
    if species_const in _SPECIES_NAME_OVERRIDES:
        return _SPECIES_NAME_OVERRIDES[species_const]
    return raw_name.title()


def make_slug(text: str) -> str:
    """Create a deterministic ASCII URL slug."""
    normalized = (
        text.replace("♀", "-f")
        .replace("♂", "-m")
        .replace("'", "")
        .replace(".", "")
    )
    normalized = unicodedata.normalize("NFKD", normalized).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")
    return slug


def build_species_aliases(species_const: str, display_name: str) -> list[str]:
    """Return extra normalized search aliases for special punctuation species."""
    aliases: list[str] = []
    if species_const == "SPECIES_NIDORAN_F":
        aliases.extend(["Nidoran F", "NidoranF"])
    elif species_const == "SPECIES_NIDORAN_M":
        aliases.extend(["Nidoran M", "NidoranM"])
    elif species_const == "SPECIES_FARFETCHD":
        aliases.append("Farfetchd")
    elif species_const == "SPECIES_MR_MIME":
        aliases.append("Mr Mime")
    elif species_const == "SPECIES_HO_OH":
        aliases.append("Ho Oh")
    elif species_const == "SPECIES_PORYGON2":
        aliases.append("Porygon 2")
    return aliases
