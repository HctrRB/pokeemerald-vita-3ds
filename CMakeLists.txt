# PS Vita build of pokeemerald (PLATFORM_VITA on top of the SDL2 backend).
#
# Prerequisites (from the repository root, see README.md):
#   make -f make_tools.mk
#   make -f vita/assets.mk -j8
# Configure and build:
#   cmake -S . -B build-vita -DCMAKE_BUILD_TYPE=Release
#   cmake --build build-vita -j8

cmake_minimum_required(VERSION 3.19)   # string(JSON) reads tools/locales/languages.json

if(NOT DEFINED CMAKE_TOOLCHAIN_FILE)
    if(NOT DEFINED ENV{VITASDK})
        message(FATAL_ERROR "VITASDK is not set; see README.md")
    endif()
    set(CMAKE_TOOLCHAIN_FILE "$ENV{VITASDK}/share/vita.toolchain.cmake" CACHE PATH "toolchain file")
endif()

project(pokeemerald_vita C)
include("$ENV{VITASDK}/share/vita.cmake" REQUIRED)

set(VITA_APP_NAME "Emerald Vita")   # neutral name; change it for your own builds
set(VITA_TITLEID  "PKEM00001")
set(VITA_VERSION  "01.00")

set(ROOT "${CMAKE_CURRENT_SOURCE_DIR}")
if(CMAKE_HOST_WIN32)
    set(HOST_EXE ".exe")
else()
    set(HOST_EXE "")
endif()
set(PREPROC "${ROOT}/tools/preproc/preproc${HOST_EXE}")

if(NOT EXISTS "${PREPROC}" OR NOT EXISTS "${ROOT}/include/constants/map_groups.h")
    message(FATAL_ERROR "Host tools or generated assets are missing. Run:\n"
                        "  make -f make_tools.mk\n  make -f vita/assets.mk -j8")
endif()

find_program(VITA_CPP     arm-vita-eabi-cpp     HINTS "$ENV{VITASDK}/bin" REQUIRED)
find_program(VITA_AS      arm-vita-eabi-as      HINTS "$ENV{VITASDK}/bin" REQUIRED)
find_program(VITA_LD      arm-vita-eabi-ld      HINTS "$ENV{VITASDK}/bin" REQUIRED)
find_program(VITA_OBJCOPY arm-vita-eabi-objcopy HINTS "$ENV{VITASDK}/bin" REQUIRED)
find_package(Python3 REQUIRED COMPONENTS Interpreter)

set(GAME_DEFINES -DNONMATCHING -DPORTABLE -DPLATFORM_SDL2 -DPLATFORM_VITA -DRENDERER_FAST_DRAW -DVOXEL_SUPPORTED -DMODERN=1 -DUBFIX)
option(VITA_LOGGING "Write VITA_LOG output to ux0:data/POKEVITA/debug.log" OFF)
if(VITA_LOGGING)
    list(APPEND GAME_DEFINES -DVITA_LOGGING)
endif()
option(VITA_TELEMETRY "Write perf_frames.csv, perf_summary.txt and ui_stall.log" OFF)
option(VITA_GPU_PROBE "Telemetry plus per-scene GPU time and the automatic bench (measuring builds only)" OFF)
if(VITA_TELEMETRY OR VITA_GPU_PROBE)
    list(APPEND GAME_DEFINES -DVITA_TELEMETRY)
endif()
if(VITA_GPU_PROBE)
    list(APPEND GAME_DEFINES -DVITA_GPU_PROBE)
endif()
option(VITA_PARALLEL_DRAW "Draw each frame on three cores" ON)
if(VITA_PARALLEL_DRAW)
    list(APPEND GAME_DEFINES -DVITA_PARALLEL_DRAW)
endif()
option(VITA_DRAW_SELFCHECK "Periodically compare parallel drawing against sequential (testing)" OFF)
if(VITA_DRAW_SELFCHECK)
    list(APPEND GAME_DEFINES -DVITA_DRAW_SELFCHECK)
endif()
set(VITA_ROM_PATH "" CACHE FILEPATH "Optional source GBA ROM for recording ROM SHA-1 and VITA_ROM_AUDIO")
option(VITA_ROM_AUDIO "Extract authentic GBA ROM samples for DirectSoundWaveData instead of HQ samples" OFF)
set(VITA_ROM_AUDIO_SED "")
set(VITA_ROM_AUDIO_MODE_STAMP "${CMAKE_BINARY_DIR}/generated/rom_audio_mode.txt")
file(GENERATE OUTPUT "${VITA_ROM_AUDIO_MODE_STAMP}" CONTENT "${VITA_ROM_AUDIO}\n")
if(VITA_ROM_AUDIO)
    if(NOT VITA_ROM_PATH AND EXISTS "${ROOT}/.assets_rom")
        file(READ "${ROOT}/.assets_rom" _vita_assets_rom)
        string(STRIP "${_vita_assets_rom}" VITA_ROM_PATH)
    endif()
    if(NOT VITA_ROM_PATH OR NOT EXISTS "${VITA_ROM_PATH}")
        message(FATAL_ERROR "VITA_ROM_AUDIO=ON requires VITA_ROM_PATH pointing to a valid Emerald GBA ROM")
    endif()
    set(VITA_ROM_AUDIO_DIR "${CMAKE_BINARY_DIR}/rom_audio")
    set(VITA_ROM_AUDIO_INC "${VITA_ROM_AUDIO_DIR}/direct_sound_data.inc")
    set(VITA_ROM_AUDIO_SED "${VITA_ROM_AUDIO_DIR}/rewrite.sed")
    add_custom_command(
        OUTPUT "${VITA_ROM_AUDIO_INC}" "${VITA_ROM_AUDIO_SED}"
        COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/vita_pak/extract_rom_audio.py"
                --rom "${VITA_ROM_PATH}"
                --manifest "${ROOT}/tools/vita_pak/rom_audio_hashes.json"
                --inc "${ROOT}/sound/direct_sound_data.inc"
                --out-dir "${VITA_ROM_AUDIO_DIR}"
                --rel-base "${ROOT}"
        DEPENDS "${VITA_ROM_PATH}"
                "${ROOT}/tools/vita_pak/extract_rom_audio.py"
                "${ROOT}/tools/vita_pak/rom_audio_hashes.json"
                "${ROOT}/sound/direct_sound_data.inc"
        COMMENT "Extracting authentic ROM WaveData samples (VITA_ROM_AUDIO=ON)"
        VERBATIM)
endif()
# Language of the build (docs/reference/VITA_UI.md, "Languages"): one code of
# tools/locales/languages.json, the only list of languages. It sets the game's GAME_LANGUAGE and,
# for any language but English, the native UI's catalog (ui2/locale.bin) and its atlas.
set(VITA_LOCALE "en" CACHE STRING "Language of the build: a code in tools/locales/languages.json")
set(LANGUAGES_JSON_FILE "${ROOT}/tools/locales/languages.json")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${LANGUAGES_JSON_FILE}")
file(READ "${LANGUAGES_JSON_FILE}" LANGUAGES_JSON)
string(JSON LANGUAGE_COUNT LENGTH "${LANGUAGES_JSON}" languages)
math(EXPR LANGUAGE_LAST "${LANGUAGE_COUNT} - 1")
set(LOCALE_GAME_LANGUAGE "")
foreach(LANGUAGE_INDEX RANGE ${LANGUAGE_LAST})
    string(JSON LANGUAGE_CODE GET "${LANGUAGES_JSON}" languages ${LANGUAGE_INDEX} code)
    if(LANGUAGE_CODE STREQUAL VITA_LOCALE)
        string(JSON LOCALE_GAME_LANGUAGE GET "${LANGUAGES_JSON}" languages ${LANGUAGE_INDEX} gameLanguage)
        string(JSON LOCALE_UNITS GET "${LANGUAGES_JSON}" languages ${LANGUAGE_INDEX} units)
    endif()
endforeach()
if(NOT LOCALE_GAME_LANGUAGE)
    message(FATAL_ERROR "VITA_LOCALE '${VITA_LOCALE}' is not in ${LANGUAGES_JSON_FILE}")
endif()
list(APPEND GAME_DEFINES -DGAME_LANGUAGE=${LOCALE_GAME_LANGUAGE})
if(NOT VITA_LOCALE STREQUAL "en")
    list(APPEND GAME_DEFINES -DUI_LOCALE_CATALOG)
endif()
if(LOCALE_UNITS STREQUAL "metric")
    list(APPEND GAME_DEFINES -DUI_METRIC_UNITS)
endif()
message(STATUS "Build language: ${VITA_LOCALE} (${LOCALE_GAME_LANGUAGE})")
list(APPEND GAME_DEFINES -DPORT_EXTERNAL_ASSETS)
string(REPLACE ";" " " GAME_DEFINES_STR "${GAME_DEFINES}")

# --- C sources: cpp -> preproc (charmap strings, INCBIN) -> compiled below ---
file(GLOB_RECURSE GAME_C CONFIGURE_DEPENDS "${ROOT}/src/*.c" "${ROOT}/gflib/*.c")
list(FILTER GAME_C EXCLUDE REGEX "\\.inc\\.c$")
list(FILTER GAME_C EXCLUDE REGEX "/src/(berry_fix_program|ereader_screen)\\.c$")

# Lets IMPLICIT_DEPENDS follow #include into these folders, so header edits
# regenerate the preprocessed sources that use them.
include_directories("${ROOT}/include" "${ROOT}/gflib" "${ROOT}/src")

set(GENERATED_C)
# (-Wno-trigraphs: "??" in game text, strings.c, is never meant as a trigraph)
foreach(SOURCE IN LISTS GAME_C)
    file(RELATIVE_PATH RELATIVE_SOURCE "${ROOT}" "${SOURCE}")
    set(OUTPUT "${CMAKE_BINARY_DIR}/generated/${RELATIVE_SOURCE}")
    get_filename_component(OUTPUT_DIR "${OUTPUT}" DIRECTORY)
    set(EXTRA_PREPROC_FLAGS "")
    # Stage scenes (one whole GBA picture each): their VBlank callbacks are reported to
    # vita_stage.c through a forced include, so the platform knows a stage is on screen without
    # editing the scene code (the approach of Emerald 3DS, compat/ctr_gba_stage.h).
    if(RELATIVE_SOURCE MATCHES "src/(intro|title_screen|credits|cable_car|rayquaza_scene)\\.c$")
        set(EXTRA_PREPROC_FLAGS "-DCTR_GBA_STAGE -include '${ROOT}/src/platform/vita/compat/ctr_gba_stage.h'")
    endif()
    add_custom_command(
        OUTPUT "${OUTPUT}"
        COMMAND "${CMAKE_COMMAND}" -E make_directory "${OUTPUT_DIR}"
        COMMAND /bin/sh -c "cd '${ROOT}' && '${CMAKE_C_COMPILER}' -E -std=gnu99 -Wno-trigraphs -iquote include -iquote gflib -iquote src ${GAME_DEFINES_STR} ${EXTRA_PREPROC_FLAGS} '${RELATIVE_SOURCE}' -o '${OUTPUT}.i' && '${PREPROC}' '${OUTPUT}.i' charmap.txt > '${OUTPUT}'"
        DEPENDS "${SOURCE}" "${PREPROC}" "${ROOT}/charmap.txt"
        IMPLICIT_DEPENDS C "${SOURCE}"
        VERBATIM)
    list(APPEND GENERATED_C "${OUTPUT}")
endforeach()

# --- Externalised data, map, script and song assembly ---
set(VITA_STAGING_ENGINE "${CMAKE_BINARY_DIR}/staging/engine")
set(VITA_STAGING_GAME "${CMAKE_BINARY_DIR}/staging/game")
set(VITA_MAPS_DIR "${CMAKE_BINARY_DIR}/generated/vita_maps")
set(VITA_MAPS_S "${VITA_MAPS_DIR}/maps.s")
set(VITA_MAP_LAYOUTS_INC "${VITA_MAPS_DIR}/map_layouts.inc")
set(VITA_LAYOUTS_BIN "${VITA_STAGING_GAME}/maps/layouts.bin")
file(GLOB_RECURSE MAP_LAYOUT_BINS CONFIGURE_DEPENDS "${ROOT}/data/layouts/*.bin")
add_custom_command(
    OUTPUT "${VITA_MAPS_S}" "${VITA_MAP_LAYOUTS_INC}" "${VITA_LAYOUTS_BIN}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/vita_pak/gen_map_data.py"
            --root "${ROOT}"
            --out-asm-dir "${VITA_MAPS_DIR}"
            --out-bin "${VITA_LAYOUTS_BIN}"
    DEPENDS "${ROOT}/tools/vita_pak/gen_map_data.py"
            "${ROOT}/data/layouts/layouts.inc"
            "${ROOT}/data/maps.s"
            ${MAP_LAYOUT_BINS}
    COMMENT "Externalising map layouts (gen_map_data)"
    VERBATIM)

# The script preprocessor expands assembly includes before invoking the assembler.
# CMake needs the included sources to detect text changes in a localized stage.
file(GLOB VITA_MYSTERY_GIFT_INCLUDES CONFIGURE_DEPENDS "${ROOT}/data/scripts/gift_*.inc")
file(GLOB_RECURSE VITA_EVENT_SCRIPT_INCLUDES CONFIGURE_DEPENDS
    "${ROOT}/data/maps/*.inc" "${ROOT}/data/scripts/*.inc" "${ROOT}/data/text/*.inc")
# Map assembly expands these includes outside CMake's C dependency scanner.
file(GLOB VITA_MAP_EVENT_INCLUDES CONFIGURE_DEPENDS
    "${ROOT}/data/maps/events.inc" "${ROOT}/data/maps/*/events.inc")
file(GLOB VITA_MAP_HEADER_INCLUDES CONFIGURE_DEPENDS
    "${ROOT}/data/maps/*.inc" "${ROOT}/data/maps/*/header.inc" "${ROOT}/data/maps/*/connections.inc")
set(VITA_MAP_CONSTANTS "${ROOT}/include/constants/map_groups.h" "${ROOT}/include/constants/map_event_ids.h"
    "${ROOT}/include/constants/flags.h" "${ROOT}/include/constants/layouts.h")
file(GLOB DATA_ASM CONFIGURE_DEPENDS "${ROOT}/data/*.s")
list(FILTER DATA_ASM EXCLUDE REGEX "/data/(maps|multiboot_berry_glitch_fix|multiboot_ereader|multiboot_pokemon_colosseum)\\.s$")
set(SCRIPT_ASM_REGEX "/data/(battle_ai_scripts|battle_anim_scripts|battle_scripts_1|battle_scripts_2|contest_ai_scripts|event_scripts|field_effect_scripts)\\.s$")
set(SCRIPT_ASM ${DATA_ASM})
list(FILTER SCRIPT_ASM INCLUDE REGEX "${SCRIPT_ASM_REGEX}")
list(FILTER DATA_ASM EXCLUDE REGEX "${SCRIPT_ASM_REGEX}")
list(APPEND DATA_ASM "${VITA_MAPS_S}")
file(GLOB SONG_ASM CONFIGURE_DEPENDS "${ROOT}/sound/songs/*.s" "${ROOT}/sound/songs/midi/*.s")

set(SPECIAL_IDS "${CMAKE_BINARY_DIR}/generated/special_ids.inc")
add_custom_command(
    OUTPUT "${SPECIAL_IDS}"
    COMMAND "${CMAKE_COMMAND}" -E make_directory "${CMAKE_BINARY_DIR}/generated"
    COMMAND /bin/sh -c "awk '/^[[:space:]]+def_special[[:space:]]/ { printf \".set SPECIAL_%s, %d\\n\", $2, id++ }' '${ROOT}/data/specials.inc' > '${SPECIAL_IDS}'"
    DEPENDS "${ROOT}/data/specials.inc"
    VERBATIM)

set(GENERATED_DATA_O)
set(GENERATED_SCRIPT_O)
set(GENERATED_SONG_O)
foreach(SOURCE IN LISTS DATA_ASM SCRIPT_ASM SONG_ASM)
    if(SOURCE STREQUAL VITA_MAPS_S)
        set(RELATIVE_SOURCE "data/maps.s")
        set(INPUT_ARG "${VITA_MAPS_S}")
    else()
        file(RELATIVE_PATH RELATIVE_SOURCE "${ROOT}" "${SOURCE}")
        set(INPUT_ARG "${RELATIVE_SOURCE}")
    endif()
    set(OUTPUT "${CMAKE_BINARY_DIR}/generated/${RELATIVE_SOURCE}.o")
    get_filename_component(OUTPUT_DIR "${OUTPUT}" DIRECTORY)
    if(SOURCE MATCHES "/sound/songs/")
        add_custom_command(
            OUTPUT "${OUTPUT}"
            COMMAND "${CMAKE_COMMAND}" -E make_directory "${OUTPUT_DIR}"
            COMMAND /bin/sh -c "cd '${ROOT}' && sed -e 's/\\.4byte/\\.word/g;s/\\.2byte/\\.short/g' '${RELATIVE_SOURCE}' > '${OUTPUT}.s' && '${VITA_AS}' -march=armv7-a -I sound -o '${OUTPUT}' '${OUTPUT}.s'"
            DEPENDS "${SOURCE}"
            VERBATIM)
        list(APPEND GENERATED_SONG_O "${OUTPUT}")
    else()
        if(SOURCE STREQUAL VITA_MAPS_S)
            set(EXTRA_ASM_DEPS "${VITA_MAP_LAYOUTS_INC}" ${VITA_MAP_HEADER_INCLUDES} ${VITA_MAP_CONSTANTS})
        elseif(RELATIVE_SOURCE STREQUAL "data/map_events.s")
            set(EXTRA_ASM_DEPS ${VITA_MAP_EVENT_INCLUDES} ${VITA_MAP_CONSTANTS})
        elseif(SOURCE MATCHES "/data/sound_data\\.s$")
            if(VITA_ROM_AUDIO)
                set(EXTRA_ASM_DEPS "${VITA_ROM_AUDIO_SED}" "${VITA_ROM_AUDIO_MODE_STAMP}")
            else()
                set(EXTRA_ASM_DEPS "${VITA_ROM_AUDIO_MODE_STAMP}")
            endif()
        elseif(RELATIVE_SOURCE STREQUAL "data/mystery_gift.s")
            set(EXTRA_ASM_DEPS ${VITA_MYSTERY_GIFT_INCLUDES})
        elseif(RELATIVE_SOURCE STREQUAL "data/event_scripts.s")
            set(EXTRA_ASM_DEPS ${VITA_EVENT_SCRIPT_INCLUDES} ${VITA_MAP_CONSTANTS})
        else()
            set(EXTRA_ASM_DEPS "")
        endif()
        if(VITA_ROM_AUDIO AND SOURCE MATCHES "/data/sound_data\\.s$")
            add_custom_command(
                OUTPUT "${OUTPUT}"
                COMMAND "${CMAKE_COMMAND}" -E make_directory "${OUTPUT_DIR}"
                # Rewrite overridden .incbin paths to the ROM-extracted WaveData samples before assembling.
                COMMAND /bin/sh -c "cd '${ROOT}' && { printf '.include \"special_ids.inc\"\\n'; '${PREPROC}' '${INPUT_ARG}' charmap.txt | '${VITA_CPP}' -I include -DMODERN=1 -DPORTABLE -DUBFIX -DGAME_LANGUAGE=${LOCALE_GAME_LANGUAGE} | '${PREPROC}' -ie '${INPUT_ARG}' charmap.txt; } | sed -f '${VITA_ROM_AUDIO_SED}' > '${OUTPUT}.s' && '${VITA_AS}' -march=armv7-a -I . -I sound -I '${CMAKE_BINARY_DIR}/generated' -o '${OUTPUT}' '${OUTPUT}.s'"
                DEPENDS "${SOURCE}" "${PREPROC}" "${ROOT}/charmap.txt" "${SPECIAL_IDS}" ${EXTRA_ASM_DEPS}
                VERBATIM)
        else()
            add_custom_command(
                OUTPUT "${OUTPUT}"
                COMMAND "${CMAKE_COMMAND}" -E make_directory "${OUTPUT_DIR}"
                # special_ids.inc and vita_maps/map_layouts.inc are found through -I.
                COMMAND /bin/sh -c "cd '${ROOT}' && { printf '.include \"special_ids.inc\"\\n'; '${PREPROC}' '${INPUT_ARG}' charmap.txt | '${VITA_CPP}' -I include -DMODERN=1 -DPORTABLE -DUBFIX -DGAME_LANGUAGE=${LOCALE_GAME_LANGUAGE} | '${PREPROC}' -ie '${INPUT_ARG}' charmap.txt; } > '${OUTPUT}.s' && '${VITA_AS}' -march=armv7-a -I . -I sound -I '${CMAKE_BINARY_DIR}/generated' -o '${OUTPUT}' '${OUTPUT}.s'"
                DEPENDS "${SOURCE}" "${PREPROC}" "${ROOT}/charmap.txt" "${SPECIAL_IDS}" ${EXTRA_ASM_DEPS}
                VERBATIM)
        endif()
        if(SOURCE MATCHES "${SCRIPT_ASM_REGEX}")
            list(APPEND GENERATED_SCRIPT_O "${OUTPUT}")
        else()
            list(APPEND GENERATED_DATA_O "${OUTPUT}")
        endif()
    endif()
endforeach()

# Game data holds pointers, so it goes to a writable section linked into .vita_gamedata.
set(GAME_DATA_OBJECT "${CMAKE_BINARY_DIR}/generated/game_data.o")
set(GAME_DATA_RSP "${CMAKE_BINARY_DIR}/generated/game_data.rsp")
set(GAME_DATA_RSP_CONTENT "")
foreach(OBJECT IN LISTS GENERATED_DATA_O)
    file(RELATIVE_PATH RELATIVE_OBJECT "${CMAKE_BINARY_DIR}/generated" "${OBJECT}")
    string(APPEND GAME_DATA_RSP_CONTENT "${RELATIVE_OBJECT}\n")
endforeach()
file(WRITE "${GAME_DATA_RSP}" "${GAME_DATA_RSP_CONTENT}")
add_custom_command(
    OUTPUT "${GAME_DATA_OBJECT}"
    COMMAND "${VITA_LD}" -r -o game_data.o.tmp @game_data.rsp
    COMMAND "${VITA_OBJCOPY}" --rename-section .rodata=.data,alloc,load,data,contents game_data.o.tmp game_data.o
    DEPENDS ${GENERATED_DATA_O} "${GAME_DATA_RSP}"
    WORKING_DIRECTORY "${CMAKE_BINARY_DIR}/generated"
    VERBATIM)
set_source_files_properties("${GAME_DATA_OBJECT}" PROPERTIES GENERATED TRUE EXTERNAL_OBJECT TRUE)

set(VITA_SCRIPT_RSP "${CMAKE_BINARY_DIR}/generated/vita_script_objects.rsp")
set(VITA_SCRIPT_RSP_CONTENT "")
foreach(OBJECT IN LISTS GENERATED_SCRIPT_O)
    string(APPEND VITA_SCRIPT_RSP_CONTENT "${OBJECT}\n")
endforeach()
file(WRITE "${VITA_SCRIPT_RSP}" "${VITA_SCRIPT_RSP_CONTENT}")
set(VITA_SCRIPT_BLOB_S "${CMAKE_BINARY_DIR}/generated/vita_script_blob.s")
set(VITA_SCRIPT_KEEP_S "${CMAKE_BINARY_DIR}/generated/vita_script_keep.s")
set(VITA_SCRIPT_BLOB_O "${CMAKE_BINARY_DIR}/generated/vita_script_blob.s.o")
set(VITA_SCRIPT_KEEP_O "${CMAKE_BINARY_DIR}/generated/vita_script_keep.s.o")
add_custom_command(
    OUTPUT "${VITA_SCRIPT_BLOB_S}" "${VITA_SCRIPT_KEEP_S}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/vita_pak/gen_script_bundle.py"
            --objects-rsp "${VITA_SCRIPT_RSP}"
            --blob-asm "${VITA_SCRIPT_BLOB_S}"
            --keep-asm "${VITA_SCRIPT_KEEP_S}"
    DEPENDS "${ROOT}/tools/vita_pak/gen_script_bundle.py"
            "${ROOT}/tools/vita_pak/vita_bundle.py"
            "${ROOT}/tools/vita_pak/elf32.py"
            "${VITA_SCRIPT_RSP}"
            ${GENERATED_SCRIPT_O}
    COMMENT "Generating script bundle reservation (.bss + keep)"
    VERBATIM)
add_custom_command(
    OUTPUT "${VITA_SCRIPT_BLOB_O}"
    COMMAND "${VITA_AS}" -march=armv7-a -o "${VITA_SCRIPT_BLOB_O}" "${VITA_SCRIPT_BLOB_S}"
    DEPENDS "${VITA_SCRIPT_BLOB_S}"
    VERBATIM)
add_custom_command(
    OUTPUT "${VITA_SCRIPT_KEEP_O}"
    COMMAND "${VITA_AS}" -march=armv7-a -o "${VITA_SCRIPT_KEEP_O}" "${VITA_SCRIPT_KEEP_S}"
    DEPENDS "${VITA_SCRIPT_KEEP_S}"
    VERBATIM)
set_source_files_properties("${VITA_SCRIPT_BLOB_O}" "${VITA_SCRIPT_KEEP_O}" PROPERTIES GENERATED TRUE EXTERNAL_OBJECT TRUE)

set(VITA_SONG_RSP "${CMAKE_BINARY_DIR}/generated/vita_song_objects.rsp")
set(VITA_SONG_RSP_CONTENT "")
foreach(OBJECT IN LISTS GENERATED_SONG_O)
    string(APPEND VITA_SONG_RSP_CONTENT "${OBJECT}\n")
endforeach()
file(WRITE "${VITA_SONG_RSP}" "${VITA_SONG_RSP_CONTENT}")
set(VITA_SONG_BLOB_S "${CMAKE_BINARY_DIR}/generated/vita_song_blob.s")
set(VITA_SONG_BLOB_O "${CMAKE_BINARY_DIR}/generated/vita_song_blob.s.o")
add_custom_command(
    OUTPUT "${VITA_SONG_BLOB_S}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/vita_pak/gen_sound_bundle.py"
            --objects-rsp "${VITA_SONG_RSP}"
            --blob-asm "${VITA_SONG_BLOB_S}"
    DEPENDS "${ROOT}/tools/vita_pak/gen_sound_bundle.py"
            "${ROOT}/tools/vita_pak/vita_bundle.py"
            "${ROOT}/tools/vita_pak/elf32.py"
            "${VITA_SONG_RSP}"
            ${GENERATED_SONG_O}
    COMMENT "Generating song bundle reservation (.bss)"
    VERBATIM)
add_custom_command(
    OUTPUT "${VITA_SONG_BLOB_O}"
    COMMAND "${VITA_AS}" -march=armv7-a -o "${VITA_SONG_BLOB_O}" "${VITA_SONG_BLOB_S}"
    DEPENDS "${VITA_SONG_BLOB_S}"
    VERBATIM)
set_source_files_properties("${VITA_SONG_BLOB_O}" PROPERTIES GENERATED TRUE EXTERNAL_OBJECT TRUE)

# --- Game side and platform side ---
# All game state (RAM, emulated VRAM/OAM/palette/IO registers in bios.c, sound, the save in
# flash) is linked first into one object whose .data/.bss become "gamedata"/"gamebss", so the
# platform layer can copy it through the linker's __start_/__stop_ symbols: its power-on state
# restarts the game (src/platform/vita/vita_reset.c). The platform side (SDL, the parallel
# renderer with its threads, widescreen, the port menu) stays outside, as does game_data.o: ROM
# data, read only.
set(PLATFORM_SIDE_REGEX "/src/platform/(sdl2|widescreen|gba_fast_draw|gba_fast_draw_b|gba_fast_draw_c)\\.c$|/src/platform/(vita|voxel|ui)/")
set(GAME_SIDE_C)
set(PLATFORM_SIDE_C)
foreach(OUTPUT IN LISTS GENERATED_C)
    if(OUTPUT MATCHES "${PLATFORM_SIDE_REGEX}")
        list(APPEND PLATFORM_SIDE_C "${OUTPUT}")
    else()
        list(APPEND GAME_SIDE_C "${OUTPUT}")
    endif()
endforeach()

# -fno-strict-aliasing / -fwrapv: the decomp relies on type punning and signed overflow
# that the GBA tolerates; without them GCC 15 may optimise that code away.
set(VITA_CPU_TUNING_OPTIONS
    -mcpu=cortex-a9
    -mtune=cortex-a9
    -mfpu=neon
    -mfloat-abi=hard)

# Options shared by both sides.
set(COMMON_COMPILE_OPTIONS
    -std=gnu99
    -O2
    ${VITA_CPU_TUNING_OPTIONS}
    -fno-strict-aliasing
    -fwrapv
    -fno-builtin
    -fcommon
    "SHELL:-iquote '${ROOT}/include'"
    "SHELL:-iquote '${ROOT}/gflib'")

# The decompiled game keeps the leniency it was written for.
set(GAME_COMPILE_OPTIONS
    ${COMMON_COMPILE_OPTIONS}
    -Wno-implicit-function-declaration
    -Wno-error=incompatible-pointer-types
    -Wno-error=int-conversion
    -Wno-error=implicit-int)

# The port's own code (src/platform) builds with the warnings on.
set(PLATFORM_COMPILE_OPTIONS
    ${COMMON_COMPILE_OPTIONS}
    -Wall
    -Wextra
    -Wno-unused-parameter
    -Wno-sign-compare
    -Wno-missing-field-initializers
    -fno-math-errno
    # Every static object is addressed by its own symbol (not as an offset from a section
    # anchor), so tools/core_boundary can tell which table a function reads.
    -fno-section-anchors)

add_library(game_side OBJECT ${GAME_SIDE_C})
target_include_directories(game_side PRIVATE "${ROOT}" "${ROOT}/sound")
target_compile_options(game_side PRIVATE ${GAME_COMPILE_OPTIONS})

# ld -r -d gives common symbols (-fcommon) their space in .bss. The object list goes through a
# response file with paths relative to the build folder (see game_data.o above).
set(GAME_COMBINED_OBJECT "${CMAKE_BINARY_DIR}/game_combined.o")
file(GENERATE OUTPUT "${CMAKE_BINARY_DIR}/game_side.abs.rsp"
     CONTENT "$<JOIN:$<TARGET_OBJECTS:game_side>,\n>\n")
add_custom_command(
    OUTPUT "${GAME_COMBINED_OBJECT}"
    COMMAND /bin/sh -c "sed -e 's|^${CMAKE_BINARY_DIR}/||' game_side.abs.rsp > game_side.rsp"
    COMMAND "${VITA_LD}" -r -d -o game_combined.o.tmp @game_side.rsp
    COMMAND "${VITA_OBJCOPY}" --rename-section .data=gamedata --rename-section .bss=gamebss game_combined.o.tmp game_combined.o
    DEPENDS game_side $<TARGET_OBJECTS:game_side> "${CMAKE_BINARY_DIR}/game_side.abs.rsp"
    WORKING_DIRECTORY "${CMAKE_BINARY_DIR}"
    COMMENT "Linking the game side (game_combined.o)"
    VERBATIM)
set_source_files_properties("${GAME_COMBINED_OBJECT}" PROPERTIES GENERATED TRUE EXTERNAL_OBJECT TRUE)

# --- Executables (PROGBITS staging image + NOLOAD Vita ELF) ---
find_package(Git QUIET)
set(GAME_VERSION_C "${CMAKE_BINARY_DIR}/version/game_version.c")
add_custom_target(game_version
    COMMAND "${CMAKE_COMMAND}" -DROOT=${ROOT} -DGIT=${GIT_EXECUTABLE} -DOUT=${GAME_VERSION_C}
            -P "${ROOT}/tools/version/game_version.cmake"
    BYPRODUCTS "${GAME_VERSION_C}"
    COMMENT "Reading the game version (git describe)"
    VERBATIM)

add_library(platform_side OBJECT ${PLATFORM_SIDE_C} "${GAME_VERSION_C}")
target_include_directories(platform_side PRIVATE "${ROOT}" "${ROOT}/sound")
target_compile_options(platform_side PRIVATE ${PLATFORM_COMPILE_OPTIONS})
add_dependencies(platform_side game_version)

set(GAMEDATA_TYPE "")
configure_file("${ROOT}/vita/vita.lds.in" "${CMAKE_BINARY_DIR}/vita_image.lds" @ONLY)
set(GAMEDATA_TYPE "(NOLOAD)")
configure_file("${ROOT}/vita/vita.lds.in" "${CMAKE_BINARY_DIR}/vita_noload.lds" @ONLY)

# SDL2's own config carries its stub libraries, which differ between VitaSDK builds
# (e.g. SDL2 built with the vitaGL backend also needs vitaGL and its dependencies).
# vitaGL renders the 3D world, GBA stage and native UI; SDL2 is kept for audio, timers, semaphores and threads.
find_package(SDL2 REQUIRED CONFIG)
set(VITA_LINK_LIBS
    SDL2::SDL2-static
    vitaGL
    vitashark
    mathneon
    SceShaccCgExt
    SceShaccCg_stub
    SceKernelDmacMgr_stub
    taihen_stub
    SceGxm_stub
    SceDisplay_stub
    ScePower_stub
    SceAudio_stub
    SceCtrl_stub
    SceTouch_stub
    SceRtc_stub
    stdc++
    m)

set(VITA_LINK_OBJECTS
    $<TARGET_OBJECTS:platform_side>
    "${GAME_COMBINED_OBJECT}"
    "${GAME_DATA_OBJECT}"
    "${VITA_SCRIPT_BLOB_O}"
    "${VITA_SCRIPT_KEEP_O}"
    "${VITA_SONG_BLOB_O}")

add_custom_target(vita_generated_blobs DEPENDS
    "${GAME_COMBINED_OBJECT}"
    "${GAME_DATA_OBJECT}"
    "${VITA_SCRIPT_BLOB_O}"
    "${VITA_SCRIPT_KEEP_O}"
    "${VITA_SONG_BLOB_O}")

add_executable(pokeemerald_image ${VITA_LINK_OBJECTS})
add_dependencies(pokeemerald_image vita_generated_blobs)
target_link_libraries(pokeemerald_image PRIVATE ${VITA_LINK_LIBS})
target_link_options(pokeemerald_image PRIVATE -Wl,-z,max-page-size=0x10000 -Wl,-z,common-page-size=0x10000 "-Wl,-T,${CMAKE_BINARY_DIR}/vita_image.lds" "-Wl,-Map,${CMAKE_BINARY_DIR}/image/pokeemerald_image.map")
set_target_properties(pokeemerald_image PROPERTIES
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/image"
    LINK_DEPENDS "${CMAKE_BINARY_DIR}/vita_image.lds")
set_property(TARGET pokeemerald_image PROPERTY RULE_LAUNCH_LINK "bash '${ROOT}/vita/vita_link.sh'")

add_executable(pokeemerald ${VITA_LINK_OBJECTS})
add_dependencies(pokeemerald vita_generated_blobs)
target_link_libraries(pokeemerald PRIVATE ${VITA_LINK_LIBS})
target_link_options(pokeemerald PRIVATE -Wl,-z,max-page-size=0x10000 -Wl,-z,common-page-size=0x10000 "-Wl,-T,${CMAKE_BINARY_DIR}/vita_noload.lds")
set_target_properties(pokeemerald PROPERTIES LINK_DEPENDS "${CMAKE_BINARY_DIR}/vita_noload.lds")

# Leaves room after the code segment for the module info vita-elf-create appends.
set_property(TARGET pokeemerald PROPERTY RULE_LAUNCH_LINK "bash '${ROOT}/vita/vita_link.sh'")

# vita-elf-create refuses .rel.* targeting NOLOAD sections; keep unstripped pokeemerald ELF for tooling.
set(POKEEMERALD_VELF_ELF "${CMAKE_BINARY_DIR}/pokeemerald.velf.elf")
add_custom_command(
    OUTPUT "${POKEEMERALD_VELF_ELF}"
    COMMAND "${VITA_OBJCOPY}" --remove-section=.rel.vita_gamedata "$<TARGET_FILE:pokeemerald>" "${POKEEMERALD_VELF_ELF}"
    DEPENDS pokeemerald "$<TARGET_FILE:pokeemerald>"
    COMMENT "Stripping NOLOAD relocations for vita-elf-create"
    VERBATIM)

# UNSAFE: the game reads and writes ux0:data/POKEVITA/.
vita_create_self(eboot.bin "${POKEEMERALD_VELF_ELF}" UNSAFE)

# The thread boundary (docs/reference/THREADS.md): no path from Core 0 or Core 2 reaches the game's code or
# writable state except through the game frame and tools/core_boundary/allow.txt, and the game
# thread never reads the game frame. No eboot.bin is made from an ELF that breaks it; the stamp
# is only written when the check passes, so a failed check runs again on the next build.
set(CORE_BOUNDARY_STAMP "${CMAKE_BINARY_DIR}/core_boundary.ok")
add_custom_command(
    OUTPUT "${CORE_BOUNDARY_STAMP}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/core_boundary/check_core_boundary.py" --strict
            --elf "$<TARGET_FILE:pokeemerald>"
            --game "${GAME_COMBINED_OBJECT}"
            --game-data "${GAME_DATA_OBJECT}"
            --allow "${ROOT}/tools/core_boundary/allow.txt"
            --report "${CMAKE_BINARY_DIR}/core_boundary_report.txt"
    COMMAND "${CMAKE_COMMAND}" -E touch "${CORE_BOUNDARY_STAMP}"
    DEPENDS pokeemerald "$<TARGET_FILE:pokeemerald>"
            "${ROOT}/tools/core_boundary/check_core_boundary.py"
            "${ROOT}/tools/core_boundary/allow.txt"
    COMMENT "Checking the thread boundary (tools/core_boundary)"
    VERBATIM)
add_custom_target(core_boundary ALL DEPENDS "${CORE_BOUNDARY_STAMP}")
add_dependencies(eboot.bin-self core_boundary)

# The documentation check (docs/README.md, "Rules for documentation"): every file, symbol and link
# a reference document or guide cites exists, none cites a line number, and a guide and its
# translation stay in step. Errors there fail the build; plans and reports only get warnings.
# It runs again when a document, the code (through the ELF) or the checker changes. A translated
# build compiles a staging tree (tools/locales/localize.py), not a git checkout: VITA_DOC_CHECK=OFF
# there, since the checker reads the repository and the English build already checks the documents.
option(VITA_DOC_CHECK "Check the documentation against the code (needs the git checkout)" ON)
if(VITA_DOC_CHECK)
file(GLOB_RECURSE DOC_FILES CONFIGURE_DEPENDS "${ROOT}/docs/*.md")
set(DOC_CHECK_STAMP "${CMAKE_BINARY_DIR}/doc_check.ok")
add_custom_command(
    OUTPUT "${DOC_CHECK_STAMP}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/doc_check/check_docs.py" --strict
            --report "${CMAKE_BINARY_DIR}/doc_check_report.txt"
    COMMAND "${CMAKE_COMMAND}" -E touch "${DOC_CHECK_STAMP}"
    DEPENDS pokeemerald "$<TARGET_FILE:pokeemerald>" ${DOC_FILES}
            "${ROOT}/README.md" "${ROOT}/CONTRIBUTING.md" "${ROOT}/NOTICE.md"
            "${ROOT}/tools/doc_check/check_docs.py" "${ROOT}/tools/doc_check/allow.txt"
    COMMENT "Checking the documentation (tools/doc_check)"
    VERBATIM)
add_custom_target(doc_check ALL DEPENDS "${DOC_CHECK_STAMP}")
add_dependencies(eboot.bin-self doc_check)
endif()

# The list of the UI's strings (tools/locales/en/ui.json, the keys of every catalog) must match the
# UI_TR / UI_N strings of the code, or a new string would never reach the translators.
file(GLOB_RECURSE UI_TEXT_SOURCES CONFIGURE_DEPENDS "${ROOT}/src/platform/*.c" "${ROOT}/src/platform/*.h")
set(UI_STRINGS_STAMP "${CMAKE_BINARY_DIR}/ui_strings.ok")
add_custom_command(
    OUTPUT "${UI_STRINGS_STAMP}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/locales/extract_ui.py" --check
    COMMAND "${CMAKE_COMMAND}" -E touch "${UI_STRINGS_STAMP}"
    DEPENDS ${UI_TEXT_SOURCES} "${ROOT}/src/title_screen.c" "${ROOT}/tools/locales/extract_ui.py"
            "${ROOT}/tools/locales/en/ui.json"
    COMMENT "Checking the UI string list (tools/locales/extract_ui.py)"
    VERBATIM)
add_custom_target(ui_strings ALL DEPENDS "${UI_STRINGS_STAMP}")
add_dependencies(eboot.bin-self ui_strings)
# Equivalent of vita_create_vpk, which joins its -a arguments into one string and splits it
# on spaces, so it breaks when the checkout path has one (e.g. "Pokemon Esmeralda").
# LiveArea images are 8-bit indexed PNGs made by vita/make_livearea.sh.
set(SCE_SYS "${ROOT}/vita/sce_sys")
set(SCE_SYS_FILES
    icon0.png
    pic0.png
    livearea/contents/bg.png
    livearea/contents/startup.png
    livearea/contents/template.xml)
set(VPK_FILE_ARGS)
set(VPK_FILE_DEPS)
# vita/sce_sys holds neutral images; your own LiveArea art can go in vita/sce_sys_custom (same
# names, not committed) and is used instead.
foreach(FILE_NAME IN LISTS SCE_SYS_FILES)
    set(SCE_FILE "${SCE_SYS}/${FILE_NAME}")
    if(EXISTS "${ROOT}/vita/sce_sys_custom/${FILE_NAME}")
        set(SCE_FILE "${ROOT}/vita/sce_sys_custom/${FILE_NAME}")
    endif()
    list(APPEND VPK_FILE_ARGS -a "${SCE_FILE}=sce_sys/${FILE_NAME}")
    list(APPEND VPK_FILE_DEPS "${SCE_FILE}")
endforeach()
# Voxel 3D diorama assets read from app0:voxel/
file(GLOB VOXEL_ASSETS CONFIGURE_DEPENDS "${ROOT}/assets/voxel/*.*")
foreach(VA IN LISTS VOXEL_ASSETS)
    get_filename_component(VA_NAME "${VA}" NAME)
    list(APPEND VPK_FILE_ARGS -a "${VA}=voxel/${VA_NAME}")
    list(APPEND VPK_FILE_DEPS "${VA}")
endforeach()

# Follower Pokemon HGSS assets consolidated into app0:followers/followers.pak
file(GLOB_RECURSE FOLLOWER_ASSETS CONFIGURE_DEPENDS
    "${ROOT}/assets/followers/mon/*.bin"
    "${ROOT}/assets/followers/text/*.bin")
if(FOLLOWER_ASSETS)
    set(FOLLOWERS_PAK "${CMAKE_BINARY_DIR}/followers.pak")
    add_custom_command(
        OUTPUT "${FOLLOWERS_PAK}"
        COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/pack_followers.py"
            --input "${ROOT}/assets/followers"
            --output "${FOLLOWERS_PAK}"
        DEPENDS "${ROOT}/tools/pack_followers.py" ${FOLLOWER_ASSETS}
        COMMENT "Packing followers.pak"
        VERBATIM)
    list(APPEND VPK_FILE_ARGS -a "${FOLLOWERS_PAK}=followers/followers.pak")
    list(APPEND VPK_FILE_DEPS "${FOLLOWERS_PAK}")
endif()

# Intro/title margin tiles read from app0:ui/intro_margins.bin
file(GLOB UI_ASSETS CONFIGURE_DEPENDS "${ROOT}/assets/ui/*.bin")
foreach(UA IN LISTS UI_ASSETS)
    get_filename_component(UA_NAME "${UA}" NAME)
    list(APPEND VPK_FILE_ARGS -a "${UA}=ui/${UA_NAME}")
    list(APPEND VPK_FILE_DEPS "${UA}")
endforeach()

# New UI atlas read from app0:ui2/ (built by tools/ui2/build_atlas.py). A non-English build packs
# the atlas with its language's letters, which build_vita.sh writes into the build folder (it needs
# Pillow, which the Python CMake finds may not have), and the UI catalog compiled from
# tools/locales/<code>/ui.json.
file(GLOB UI2_ASSETS CONFIGURE_DEPENDS "${ROOT}/assets/ui2/*.bin")
foreach(UA IN LISTS UI2_ASSETS)
    get_filename_component(UA_NAME "${UA}" NAME)
    if(NOT VITA_LOCALE STREQUAL "en" AND UA_NAME STREQUAL "ui_atlas.bin")
        set(UA "${CMAKE_BINARY_DIR}/ui2/ui_atlas.bin")
        if(NOT EXISTS "${UA}")
            message(FATAL_ERROR "${UA} is missing: build a non-English VPK with build_vita.sh (VITA_LOCALE=${VITA_LOCALE})")
        endif()
    endif()
    list(APPEND VPK_FILE_ARGS -a "${UA}=ui2/${UA_NAME}")
    list(APPEND VPK_FILE_DEPS "${UA}")
endforeach()
if(NOT VITA_LOCALE STREQUAL "en")
    set(LOCALE_BIN "${CMAKE_BINARY_DIR}/ui2/locale.bin")
    add_custom_command(OUTPUT "${LOCALE_BIN}"
        COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/locales/compile_ui.py" --locale "${VITA_LOCALE}" --out "${LOCALE_BIN}"
        DEPENDS "${ROOT}/tools/locales/compile_ui.py" "${LANGUAGES_JSON_FILE}"
                "${ROOT}/tools/locales/en/ui.json" "${ROOT}/tools/locales/${VITA_LOCALE}/ui.json"
        COMMENT "Compiling the ${VITA_LOCALE} UI catalog"
        VERBATIM)
    list(APPEND VPK_FILE_ARGS -a "${LOCALE_BIN}=ui2/locale.bin")
    list(APPEND VPK_FILE_DEPS "${LOCALE_BIN}")
endif()

# --- External bundles, INCBIN index, engine ABI, and emeraldvita.pak ---
set(VITA_GAMEDATA_BIN "${VITA_STAGING_GAME}/gamedata/gamedata.bin")
set(VITA_GAMEDATA_REL "${VITA_STAGING_ENGINE}/gamedata/gamedata.rel")
add_custom_command(
    OUTPUT "${VITA_GAMEDATA_BIN}" "${VITA_GAMEDATA_REL}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/vita_pak/gen_gamedata_bundle.py"
            --image "$<TARGET_FILE:pokeemerald_image>"
            --elf "$<TARGET_FILE:pokeemerald>"
            --out-dir "${VITA_STAGING_GAME}/gamedata"
            --rel-dir "${VITA_STAGING_ENGINE}/gamedata"
    DEPENDS pokeemerald_image pokeemerald "$<TARGET_FILE:pokeemerald_image>" "$<TARGET_FILE:pokeemerald>"
            "${ROOT}/tools/vita_pak/gen_gamedata_bundle.py"
            "${ROOT}/tools/vita_pak/vita_bundle.py"
            "${ROOT}/tools/vita_pak/elf32.py"
    COMMENT "Generating .vita_gamedata bundle"
    VERBATIM)

set(VITA_SCRIPTS_BIN "${VITA_STAGING_GAME}/scripts/scripts.bin")
set(VITA_SCRIPTS_REL "${VITA_STAGING_ENGINE}/scripts/scripts.rel")
add_custom_command(
    OUTPUT "${VITA_SCRIPTS_BIN}" "${VITA_SCRIPTS_REL}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/vita_pak/gen_script_bundle.py"
            --objects-rsp "${VITA_SCRIPT_RSP}"
            --elf "$<TARGET_FILE:pokeemerald>"
            --out-dir "${VITA_STAGING_GAME}/scripts"
            --rel-dir "${VITA_STAGING_ENGINE}/scripts"
    DEPENDS pokeemerald "$<TARGET_FILE:pokeemerald>" "${VITA_SCRIPT_RSP}" ${GENERATED_SCRIPT_O}
            "${ROOT}/tools/vita_pak/gen_script_bundle.py"
            "${ROOT}/tools/vita_pak/vita_bundle.py"
            "${ROOT}/tools/vita_pak/elf32.py"
    COMMENT "Generating scripts bundle"
    VERBATIM)

set(VITA_SONGS_BIN "${VITA_STAGING_GAME}/sound/songs.bin")
set(VITA_SONGS_REL "${VITA_STAGING_ENGINE}/sound/songs.rel")
add_custom_command(
    OUTPUT "${VITA_SONGS_BIN}" "${VITA_SONGS_REL}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/vita_pak/gen_sound_bundle.py"
            --objects-rsp "${VITA_SONG_RSP}"
            --elf "$<TARGET_FILE:pokeemerald>"
            --out-dir "${VITA_STAGING_GAME}/sound"
            --rel-dir "${VITA_STAGING_ENGINE}/sound"
    DEPENDS pokeemerald "$<TARGET_FILE:pokeemerald>" "${VITA_SONG_RSP}" ${GENERATED_SONG_O}
            "${ROOT}/tools/vita_pak/gen_sound_bundle.py"
            "${ROOT}/tools/vita_pak/vita_bundle.py"
            "${ROOT}/tools/vita_pak/elf32.py"
    COMMENT "Generating songs bundle"
    VERBATIM)

set(VITA_ASSET_INDEX_BIN "${VITA_STAGING_ENGINE}/assets/asset_index.bin")
add_custom_command(
    OUTPUT "${VITA_ASSET_INDEX_BIN}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/vita_pak/gen_asset_table.py"
            --root "${ROOT}"
            --elf "$<TARGET_FILE:pokeemerald>"
            --out-engine-dir "${VITA_STAGING_ENGINE}"
            --out-game-dir "${VITA_STAGING_GAME}"
    DEPENDS pokeemerald "$<TARGET_FILE:pokeemerald>"
            "${ROOT}/tools/vita_pak/gen_asset_table.py"
            "${ROOT}/tools/vita_pak/elf32.py"
    COMMENT "Indexing and staging externalised INCBIN assets"
    VERBATIM)

set(VITA_ABI_BIN "${VITA_STAGING_ENGINE}/engine/abi.bin")
add_custom_command(
    OUTPUT "${VITA_ABI_BIN}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/vita_pak/staging.py" abi
            --game-dir "${VITA_STAGING_GAME}"
            --out "${VITA_ABI_BIN}"
    DEPENDS "${VITA_LAYOUTS_BIN}" "${VITA_GAMEDATA_BIN}" "${VITA_SCRIPTS_BIN}"
            "${VITA_SONGS_BIN}" "${VITA_ASSET_INDEX_BIN}"
            "${ROOT}/tools/vita_pak/staging.py" "${ROOT}/tools/vita_pak/pak.py"
    COMMENT "Computing engine ABI digest"
    VERBATIM)

set(EMERALDVITA_PAK "${CMAKE_BINARY_DIR}/emeraldvita.pak")
if(VITA_ROM_PATH AND EXISTS "${VITA_ROM_PATH}")
    set(VITA_ROM_ARGS --rom "${VITA_ROM_PATH}")
else()
    set(VITA_ROM_ARGS "")
endif()
add_custom_command(
    OUTPUT "${EMERALDVITA_PAK}"
    COMMAND "${Python3_EXECUTABLE}" "${ROOT}/tools/vita_pak/staging.py" pak
            --game-dir "${VITA_STAGING_GAME}"
            --out "${EMERALDVITA_PAK}"
            --abi-file "${VITA_ABI_BIN}"
            --global-h "${ROOT}/include/constants/global.h"
            ${VITA_ROM_ARGS}
    DEPENDS "${VITA_ABI_BIN}" "${VITA_LAYOUTS_BIN}" "${VITA_GAMEDATA_BIN}"
            "${VITA_SCRIPTS_BIN}" "${VITA_SONGS_BIN}" "${VITA_ASSET_INDEX_BIN}"
            "${ROOT}/tools/vita_pak/staging.py" "${ROOT}/tools/vita_pak/pak.py"
    COMMENT "Packing emeraldvita.pak"
    VERBATIM)

list(APPEND VPK_FILE_ARGS
    -a "${VITA_ABI_BIN}=engine/abi.bin"
    -a "${VITA_ASSET_INDEX_BIN}=assets/asset_index.bin"
    -a "${VITA_GAMEDATA_REL}=gamedata/gamedata.rel"
    -a "${VITA_SCRIPTS_REL}=scripts/scripts.rel"
    -a "${VITA_SONGS_REL}=sound/songs.rel"
    -a "${EMERALDVITA_PAK}=emeraldvita.pak")
list(APPEND VPK_FILE_DEPS
    "${VITA_ABI_BIN}" "${VITA_ASSET_INDEX_BIN}" "${VITA_GAMEDATA_REL}"
    "${VITA_SCRIPTS_REL}" "${VITA_SONGS_REL}" "${EMERALDVITA_PAK}")

set(PARAM_SFO "${CMAKE_BINARY_DIR}/param.sfo")
add_custom_command(
    OUTPUT "${PARAM_SFO}"
    COMMAND "${VITA_MKSFOEX}" -d ATTRIBUTE2=12 -s APP_VER=${VITA_VERSION} -s TITLE_ID=${VITA_TITLEID} "${VITA_APP_NAME}" "${PARAM_SFO}"
    DEPENDS "${CMAKE_BINARY_DIR}/eboot.bin"
    COMMENT "Generating param.sfo"
    VERBATIM)
add_custom_command(
    OUTPUT "${CMAKE_BINARY_DIR}/pokeemerald.vpk"
    COMMAND "${VITA_PACK_VPK}" ${VPK_FILE_ARGS} -s "${PARAM_SFO}" -b "${CMAKE_BINARY_DIR}/eboot.bin" "${CMAKE_BINARY_DIR}/pokeemerald.vpk"
    DEPENDS "${PARAM_SFO}" "${CMAKE_BINARY_DIR}/eboot.bin" ${VPK_FILE_DEPS}
    COMMENT "Building pokeemerald.vpk"
    VERBATIM)
add_custom_target(pokeemerald-vpk ALL DEPENDS "${CMAKE_BINARY_DIR}/pokeemerald.vpk")
add_dependencies(pokeemerald-vpk eboot.bin-self)
