# Web VPK Builder and externalized game data

Type: reference · Audience: developers · Status: current
Verified against: `24eeefaa`

How the port separates copyrighted game data from `eboot.bin` (`PORT_EXTERNAL_ASSETS`) so players
can build their own English (`BPEE`) or Spanish (`BPES`) `pokeemerald.vpk` directly in a browser
without installing VitaSDK, vitaGL or Python.

## Overview

The architecture splits the VPK into two parts:

1. **Clean engine payload (`EmeraldVita-WebPayload.zip` + `web-manifest.json`):** compiled Vita
   runtime (`eboot.bin`), relocation tables (`.rel`), external asset index (`assets/asset_index.bin`),
   stripped UI atlas (`ui2/ui_atlas_clean.bin`), LiveArea art, pure-Python builder package
   (`builder/pokeemerald_vita_builder/`), and ROM-rebuilding recipes (`emeraldvita.recipe`). Holds
   zero copyrighted ROM, art or audio bytes, enforced by `tools/vita_pak/release_audit.py`.
2. **ROM-reconstructed game data (`emeraldvita.pak`, `voxel/`, `ui/`, `ui2/ui_atlas.bin`,
   `followers/followers.pak`):** rebuilt locally in the player's browser (or Python CLI) from a
   legitimately owned Pokémon Emerald `.gba` dump. The ROM never leaves the user's device.

## 1. Externalized game data (`PORT_EXTERNAL_ASSETS`)

When `PORT_EXTERNAL_ASSETS` is enabled in `CMakeLists.txt`, game data is kept out of `eboot.bin`:

- **Dual-link build:** `CMakeLists.txt` links a full-data reference ELF (`pokeemerald_image`) alongside
  the shipping `pokeemerald` ELF (linked with `vita/vita.lds.in`, where `.vita_gamedata`,
  `.vita_scripts` and `.vita_songs` are NOLOAD reservations).
- **Bundle extraction (`tools/vita_pak/`):**
  - `gen_gamedata_bundle.py`, `gen_script_bundle.py`, `gen_sound_bundle.py` extract the three
    data payloads and their ASLR relocation tables (`gamedata/gamedata.rel`, `scripts/scripts.rel`,
    `sound/songs.rel`).
  - `gen_map_data.py` extracts wait-free map layouts (`maps/layouts.bin`).
  - `gen_asset_table.py` builds `assets/asset_index.bin` mapping externalized `INCBIN` stubs to
    packed asset paths.
  - `staging.py` and `pak.py` compute the 32-bit FNV-1a ABI digest (`engine/abi.bin`) and pack all
    game payloads and `data/` / `graphics/` files into `emeraldvita.pak` (`VITA_PAK_MAGIC`).
- **Boot order (`MainThread_Boot` in `src/platform/sdl2.c`):**
  `VitaData_Init` → `VitaBundles_Init` → `VitaMaps_Init` → `VitaAssets_Init` run **before**
  `ModManager_Init` (which reads `gWildMonHeaders_ROM` inside `.vita_gamedata`) and before
  `VitaReset_TakeBootSnapshot` (which snapshots relocated boot state).
- **`INCBIN` stub invariants (`include/platform/port_assets.h`, `src/platform/vita/vita_assets.c`):**
  Externalized `INCBIN` symbols in `eboot.bin` are small stubs. Any code that indexes, advances
  pointers or checks sizes must resolve through `Port_ResolveAssetPointer`,
  `Port_ResolveAssetPointerSized`, `Port_IsAssetStub` or `Port_GetAssetSizeExact` (called on the
  original stub pointer, before pointer arithmetic). Examples:
  - `DmaCopyLarge_ResolveSrc` before block-loop DMA advances (`src/dma3_manager.c`).
  - `LoadPaletteWithOffset` and `CopyPaletteIntoBufferUnfaded` (`src/palette.c`, `src/intro.c`).
  - `Menu_GetStdPal` (`src/menu.c`).
  - `InitFlowerFrames` and `InitAshGrassTexel` (`src/platform/voxel/voxel_renderer.c`).
  - `PortDoor_Get` (`src/field_door.c`): resolves `sPortDoor.gfx->tiles` before adding
    `sPortDoor.offset` and checks `Port_GetAssetSizeExact` on the raw stub pointer.

Before normalizing or hashing a ROM, the browser checks a flat file's size and reads ZIP archives
by range. It reads a bounded tail and directory, then reads or streams just the chosen ROM entry.
The Python CLI opens ZIP paths as files and bounds the selected member's read. Both apply the
cartridge size limit before padding trimmed dumps with FF bytes. The browser extracts the
distribution manifest under its own 1 MiB entry limit.

## 2. Clean payload packaging (`tools/vita_pak/`)

Build English in `build-vita/` and each localized variant in `build-vita-<locale>/`. Pass `-RomAudio`
when preparing a build for the web payload.

1. **`gen_recipe.py`:** decomposes every entry of `emeraldvita.pak` into ROM copies, byte fills,
   record remaps, LZ77 decompressions and `VITAREL` pointer sites (`emeraldvita.recipe`), auditing
   unexplained literals so no copyrightable game data slips into the literal pool.
     The recipe represents remaining runs of zero bytes as fill operations.
2. **`voxel_precompile.py`:** replaces `voxel/regions.bin`, `voxel/signposts.bin`,
   `voxel/buildings.bin`, `voxel/relief.bin` and `ui/intro_margins.bin` references in
   `emeraldvita.recipe` with deterministic `EM3D` bytecode programs (`builder/pokeemerald_vita_builder/precompiled.py`)
   that reconstruct every output byte-for-byte from ROM tilesets and palettes with zero non-ROM
   texels. Spanish builds pass `--voxel-dir` pointing at `build-vita-es/voxel` so localized building
   textures match the native Spanish VPK.
3. **`build_web_payload.py`:** strips GBA UI sprites into `ui2/ui_atlas_clean.bin` (`strip_ui_atlas`
   in `builder/pokeemerald_vita_builder/ui_atlas.py`), packages the English (`payload/`) and optional localized (`payload/<locale>/`)
   binaries, recipes, LiveArea art, licences and `builder/pokeemerald_vita_builder/` into
   `EmeraldVita-WebPayload.zip`, and writes `web-manifest.json` (`webmanifest.py`). Only add variants
   that pass the recipe limits and release audit. The build tool accepts `--fr-build`, `--it-build`
   and `--pt-br-build` for explicitly supplied build directories.
4. **`release_audit.py`:** scans `EmeraldVita-WebPayload.zip` against clean EN, ES, FR and IT ROMs with
   exact sliding-window matching (`--web-payload --strict`), verifying manifest hashes, clean
   atlases, zero non-ROM texels and ROM match limits.

For PT-BR, generate the recipe with `gen_recipe.py --translation tools/locales/pt_br` and the
English dump. The generator reconstructs the staged files, attributes matches to the community
catalog and checks the unexplained bytes against its usual limits. When auditing a PT-BR payload,
pass the staged tree with `--pt-br-stage build-vita-pt_br/stage`. The auditor still scans the
complete recipe against BPEE. It reports individual matching bytes in other cartridges separately only where the
reconstructed script or game data verifies their catalog origin. Unverified bytes inside a
mixed match still count toward the normal audit limit.

## 3. Browser VPK builder (`web/` and `builder/`)

The static site in `web/` runs entirely in the browser. Clean French (`BPEF`) and Italian (`BPEI`)
dumps select their own variants. The language selector for an
English dump offers Brazilian Portuguese when that variant is present for the same SHA-1.

| File | Role |
|---|---|
| `web/index.html`, `web/css/app.css`, `web/css/design-system.css` | Bilingual (`EN` / `ES`) responsive landing page, header `.port-switch` selector linking `Emerald` (`https://hctrrb.github.io/pokeemerald-vita-3ds/`) and `FireRed` (`https://hctrrb.github.io/pokefirered-vita/`), OLED mode showcase, feature overview, 11-capture gallery and VPK builder card (including the top release version panel linking to GitHub Releases) |
| `web/js/i18n.js` | English and Spanish UI strings kept in strict key parity (`builder/tests/test_web.py`), plus optional `?lang=` query parameter override for cross-port navigation |
| `web/js/rom-check.js` | Client-side ROM validation (size, header code, SHA-1 for `BPEE`, `BPES`, `BPEF` and `BPEI`) |
| `web/js/app.js` | Updates cross-port header links with `?lang=` (`refreshPortLinks`), fetches `./web-manifest.json` and `./EmeraldVita-WebPayload.zip` (with manual ZIP fallback), syncs the builder card's current version badge and GitHub Release link from `web-manifest.json` (falling back to the GitHub latest-release API if unavailable), drives worker progress and triggers VPK download |
| `web/js/builder-worker.js` | Dedicated Web Worker: loads Pyodide + `lzma`, verifies every payload entry against `web-manifest.json`, prefetches pinned HGSS follower sprites over HTTPS with SHA-256 checks, and runs `pokeemerald_vita_builder.web.run_web_build` |
| `builder/pokeemerald_vita_builder/` | Pure-Python builder (`web.py`, `build.py`, `recipe.py`, `precompiled.py`, `pak.py`, `ui_atlas.py`, `vtree.py`, `followers.py`, `webmanifest.py`) |
| `tools/vita_pak/serve_web.py` | Local development server exposing `web/` alongside `dist/web-manifest.json` and `dist/EmeraldVita-WebPayload.zip` on one origin |
| `builder/tests/test_web.py` | Unit, frontend i18n/CSS contract, and EN/ES native-VPK parity tests |

## 4. GitHub Pages deployment (`.github/workflows/pages.yml`)

`.github/workflows/pages.yml` stages `web/` into `_site/`, downloads `EmeraldVita-WebPayload.zip`
and `web-manifest.json` from a GitHub Release (`gh release download`), validates every file hash
against `web-manifest.json`, and publishes `_site/` to GitHub Pages so `app.js` fetches the payload
same-origin without CORS redirects.

Publishing a stable release targeting `main` triggers Pages automatically and pins the download
to the published tag. Attach both assets before publishing. Pushes to the site on `main` use the
latest eligible release with both assets. Both paths use the site source on `main`.

The hosted manifest identifies the ZIP by its SHA-256. The browser requests that archive from
the corresponding same-origin path. The workflow checks the public manifest and ZIP path after
deployment so stale assets surface as a deployment failure.
