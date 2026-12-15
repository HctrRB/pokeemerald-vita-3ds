# Building

Type: guide · Audience: developers · Status: current
Verified against: `24eeefaa`

`build_all.ps1` (Windows) or `./build_all.sh` (in MSYS2) installs everything below and runs every
step; users should follow [BUILD_YOUR_OWN.md](BUILD_YOUR_OWN.md). This page is the detail behind
it, for development.

The repository's path must not contain spaces or accents: `make` and the decomp's rules cannot
handle them (`build_all.ps1` refuses such a folder).

## Requirements (Windows)

1. [MSYS2](https://www.msys2.org) in `C:\msys64`. In the **MSYS** shell:
   ```sh
   pacman -Syu
   pacman -S --needed make git cmake tar bzip2 xz wget curl python patch pkgconf diffutils \
       mingw-w64-x86_64-gcc mingw-w64-x86_64-libpng mingw-w64-x86_64-pkgconf \
       mingw-w64-x86_64-python mingw-w64-x86_64-python-pillow
   ```
   The generators run with MINGW64's Python and Pillow; no Windows Python is needed.
2. VitaSDK 2026.08 with the vitaGL and SDL2 packages (MSYS shell; keep the two `export` lines in
   `~/.bash_profile`):
   ```sh
   export VITASDK=/usr/local/vitasdk PATH=/usr/local/vitasdk/bin:$PATH VITASDK_CHANNEL=2026.08
   export TAR_OPTIONS=--force-local
   mkdir -p /c/vdpm-tmp && export TMPDIR=$(cygpath -m /c/vdpm-tmp)
   git clone --depth 1 https://github.com/vitasdk/vdpm /tmp/vdpm && (cd /tmp/vdpm && ./bootstrap-vitasdk.sh)
   VDPM_NONINTERACTIVE=1 vdpm install vitaGL sdl2
   ```
   The base VitaSDK has none of the libraries the game links: `vitaGL` brings vitaShaRK,
   libmathneon, SceShaccCgExt and taihen with it. Without them the build stops at
   `vitaGL.h: No such file or directory`.
   Check with `arm-vita-eabi-gcc --version` and `vdpm list`.

MSYS2 pitfalls: the Windows-form `TMPDIR` avoids `vdpm-channel: cannot open file`, and
`TAR_OPTIONS=--force-local` stops tar reading `C:/…` as a host.

## Steps

From the repository root:

0. **Game files** (once): this repository does not carry the game's graphics, sounds or binary
   data. `./fetch_assets.sh <your Emerald dump>` in the MINGW64 shell (or
   `fetch_assets.ps1 -Rom <dump>` from PowerShell) checks the dump, downloads them and
   generates the files made from them. Generators run there must read only downloaded sources
   (PNG, `.bin`, `.pal`): the conversion in step 2 has not run yet on a new copy.
1. **Host tools** (once), MINGW64 shell:
   ```sh
   make -f make_tools.mk -j8 CC="gcc -static" CXX="g++ -static"
   ```
   For this integration branch, before generating assets, run
   `python tools/fixtures/restore_event_inputs.py <path-to-emerald-3ds>` from the repository root.
   Use a local checkout containing the v0.6.0 commit. This restores only ignored event map and
   tileset inputs from patches 0097 through 0099. Existing matching inputs are skipped.
2. **Game assets** (once, and after editing graphics, maps, sound or JSON):
   ```sh
   make -f vita/assets.mk -j8
   ```
3. **VPK**, from PowerShell:
   ```powershell
   powershell.exe -ExecutionPolicy Bypass -File .\build_vita.ps1
   ```
   or from the MSYS shell: `./build_vita.sh`.

Output: `build-vita/pokeemerald.vpk`, plus `eboot.bin`, the ELF `build-vita/pokeemerald` (keep it:
crash dumps are decoded against it), `build-vita/core_boundary_report.txt` and
`build-vita/doc_check_report.txt` (steps 7 and 8 below). `build_vita.sh` drops a CMake cache created in
another checkout path; for a clean rebuild delete `build-vita/`.

## CMake options

| Option | Default | Effect |
|---|---|---|
| `VITA_PARALLEL_DRAW` | ON | Draw GBA frames on the worker threads. Also enables the 288-px widescreen lines |
| `VITA_LOGGING` | OFF | `VITA_LOG` writes `ux0:data/POKEVITA/debug.log` |
| `VITA_TELEMETRY` | OFF | Write `perf_frames.csv`, `perf_summary.txt` and `ui_stall.log` to `ux0:data/POKEVITA/` |
| `VITA_GPU_PROBE` | OFF | Measuring build: telemetry plus GPU time per render target and the automatic bench ([DEBUGGING.md](DEBUGGING.md)). `build_vita.ps1 -Probe` builds it in `build-vita-probe/` |
| `VITA_DRAW_SELFCHECK` | OFF | Testing: compare parallel and sequential drawing periodically |
| `VITA_ROM_AUDIO` | OFF | Extract authentic GBA ROM samples for `DirectSoundWaveData` instead of HQ samples (`build_vita.ps1 -RomAudio -Rom <dump>`) |
| `VITA_LOCALE` | `en` | Language of the build, a code of `tools/locales/languages.json`: sets `GAME_LANGUAGE` and the units and, for any other language, packs its UI catalog (`ui2/locale.bin`) and an atlas with its letters. `build_vita.ps1 -Locale <code>` builds it in `build-vita-<code>/`; a language whose game text comes from its official ROM also takes `-Rom <file>`, and is compiled from a staging tree made by `tools/locales/localize.py` ([ADDING_A_LANGUAGE.md](ADDING_A_LANGUAGE.md)). `build_all` picks it from the cartridge's game code |
| `VITA_DOC_CHECK` | ON | Run the documentation check; a staged (translated) build turns it off, since its tree is not the git checkout |

## What CMakeLists.txt does

1. Collects every `src/**/*.c` and `gflib/*.c` (glob).
2. **Preprocesses** each game file with `arm-vita-eabi-gcc -E`, then `tools/preproc` (charmap
   strings, `INCBIN`), into `build-vita/generated/`. Some files get extra forced includes here
   (`src/intro.c` gets `src/platform/vita/compat/ctr_gba_stage.h`).
3. Compiles both sides with `-O2 -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -fno-strict-aliasing
   -fwrapv -fno-builtin -fcommon` (`COMMON_COMPILE_OPTIONS`). The decomp relies on type punning and
   signed overflow, hence `-fno-strict-aliasing` and `-fwrapv`. The platform side adds
   `-Wall -Wextra` and `-fno-section-anchors` (every static table addressed by its own symbol, for
   step 7). CMake's Release flags put `-O3` first; the project's own `-O2` comes later and wins.
4. Assembles `data/*.s` and the songs into one `game_data.o` (`.rodata` renamed to `.data`
   because it holds pointers).
5. Links the game side into `game_combined.o` with its `.data`/`.bss` renamed (`gamedata`/`gamebss`), so all game
   state sits between known symbols and `vita_reset.c` can restore a power-on copy for resets. `vita_reset.c` places
   a 4-byte sentinel in `.noinit` (after `gamebss`) so `__stop_gamebss` stays strictly below the RW segment's
   `p_vaddr + p_memsz` and its relocations are preserved in `.sce.rel` by `vita-elf-create`.
6. Links through `vita/vita_link.sh` (pads the code segment for `vita-elf-create`).
7. Checks the thread boundary on the linked ELF (`tools/core_boundary/check_core_boundary.py
   --strict`, target `core_boundary`): no path from Core 0 or Core 2 may reach the game side's code
   or writable state except as `tools/core_boundary/allow.txt` declares, and the game thread may not
   read Core 0's pinned game frame ([THREADS.md](../reference/THREADS.md)). `eboot.bin` depends on its stamp
   (`core_boundary.ok`): a violation fails the build, and the report says which path.
8. Checks the documentation (`tools/doc_check/check_docs.py --strict`, target `doc_check`): every
   file, symbol and link a reference document or guide cites exists, none cites a line number, and
   a guide and its translation stay in step. Errors there fail the build; plans and reports only
   get warnings (`build-vita/doc_check_report.txt`). Names that are not in the repository (files
   on the console, build outputs, SDK fields, external generators) are listed in
   `tools/doc_check/allow.txt`.
   Symbols are looked up only in files git tracks, so private or ignored files cannot hide a
   symbol that a public clone lacks.
9. With `PORT_EXTERNAL_ASSETS`, links the full-data `pokeemerald_image` ELF alongside the NOLOAD `pokeemerald` ELF, extracts `gamedata/gamedata.bin`, `scripts/scripts.bin`, `sound/songs.bin`, `maps/layouts.bin`, `assets/asset_index.bin`, `.rel` relocation tables, and `engine/abi.bin` (`tools/vita_pak/`), and packs the game data and `INCBIN` files into `emeraldvita.pak`.
10. `vita_create_self(... UNSAFE)` (the app writes `ux0:data/`), then `vita-mksfoex` and
   `vita-pack-vpk` called directly (`vita_create_vpk` breaks on paths with spaces).
11. Packs `vita/sce_sys/` (LiveArea), `emeraldvita.pak`, `engine/abi.bin`, `assets/asset_index.bin`, `gamedata/gamedata.rel`, `scripts/scripts.rel`, `sound/songs.rel`, `assets/voxel/` → `voxel/`, `assets/ui/` → `ui/`,
   `assets/ui2/` → `ui2/`, and `assets/followers/{mon,text}/*.bin` packed by
   `tools/pack_followers.py` into `followers/followers.pak` (PKF1 container).
12. Optional web payload packaging (`tools/vita_pak/`). Build with `-RomAudio`, generate and
    precompile each supported cartridge's recipe, then run `release_audit.py` against all the ROMs
    accepted by the payload. See [WEB_BUILDER.md](../reference/WEB_BUILDER.md).
13. Browser VPK builder (`web/`, `.github/workflows/pages.yml`): responsive bilingual (`EN | ES`) landing page (`web/index.html`, `web/js/i18n.js`, `web/js/app.js`) with an interactive `960×544` OLED mode showcase, six feature cards, 11-capture gallery/lightbox (`web/assets/web/captures/`), a synced GitHub Release version panel in the builder card, and a Pyodide Web Worker (`web/js/builder-worker.js`) running `pokeemerald_vita_builder.web.run_web_build` client-side; `tools/vita_pak/serve_web.py` serves `web/` locally alongside `dist/`, and `builder/tests/test_web.py` validates frontend i18n/design contracts and EN/ES VPK parity.

Title ID `PKEM00001`. LiveArea PNGs must be 8-bit indexed; `vita/make_livearea.sh` converts
full-colour art (needs `mingw-w64-x86_64-imagemagick`).

## Packaging the Web Builder payload

After building the English and localized VPKs, generate the clean
`dist/` payload and verify the strict ROM audit and native VPK parity (architecture details in
[WEB_BUILDER.md](../reference/WEB_BUILDER.md)):

```powershell
# 1. Recipes and zero-non-ROM-texel voxel bytecode (EN and ES)
python tools/vita_pak/gen_recipe.py --build-dir build-vita --rom "<en.gba>" --out build-vita/emeraldvita.recipe
python tools/vita_pak/voxel_precompile.py --recipe build-vita/emeraldvita.recipe --rom "<en.gba>"
python tools/vita_pak/gen_recipe.py --build-dir build-vita-es --rom "<es.gba>" --out build-vita-es/emeraldvita.recipe
python tools/vita_pak/voxel_precompile.py --recipe build-vita-es/emeraldvita.recipe --rom "<es.gba>" --voxel-dir build-vita-es/voxel
# Repeat for FR and IT using their own ROMs and matching symbol files (`--symbols`).
# For PT-BR use the English ROM and `gen_recipe.py --translation tools/locales/pt_br`.

# 2. Package EmeraldVita-WebPayload.zip + web-manifest.json and run strict ROM-leak audit
python tools/vita_pak/build_web_payload.py --fr-build build-vita-fr --it-build build-vita-it --pt-br-build build-vita-pt_br --out-dir dist
python tools/vita_pak/release_audit.py --zip dist/EmeraldVita-WebPayload.zip --web-payload --rom "<en.gba>" --rom "<es.gba>" --rom "<fr.gba>" --rom "<it.gba>" --pt-br-stage build-vita-pt_br/stage --strict

# 3. Run unit, web contract and EN/ES native parity tests, or preview locally
python -m unittest discover -s builder/tests -v
python tools/vita_pak/serve_web.py --host 127.0.0.1 --port 8080
```

## Installing and testing

- **PS Vita**: install the VPK with VitaShell (HENkaku/Ensō, *Enable Unsafe Homebrew*).
  Disable overclock plugins for this title; the game sets its own clocks.
- **Vita3K**: the current build shows a black screen there, so test on hardware. Even when it
  runs, it is no guide to performance (it runs the ARM code much faster than the console):
  measure on hardware with the telemetry ([DEBUGGING.md](DEBUGGING.md)).

## Warnings

The build prints no warnings; keep it that way. The flags are split in `CMakeLists.txt`:
the decompiled game keeps the leniency it was written for (`-Wno-implicit-function-declaration`
and friends), while `src/platform/` builds with `-Wall -Wextra` (only unused parameters, sign
comparisons and missing field initialisers are left out). The preprocessing step passes
`-Wno-trigraphs`, since `??` in game text is never meant as one.

### Local Spanish world candidate

Pass -WorldDir to build_vita.ps1 with -Locale es and the normal local ROM arguments. Point it at a private directory containing official-buildings.bin, official-regions.bin, official-relief.bin and official-signposts.bin reconstructed from the Spanish Emerald 3DS v0.6.0 inputs. The optional assembler verifies pinned SHA-256 digests and creates Emerald-Vita-ES-Mundo.vpk beside pokeemerald.vpk. Only use the extra file after a successful command. Failure preserves the previous candidate. The standard build remains available without world data. Keep inputs and VPKs outside version control.
