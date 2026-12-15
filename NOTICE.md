# Notices

This repository combines the pret decompilation, code from two earlier ports, original PS Vita
code and a few third-party components. Each part keeps its own terms. This file lists them;
[LICENSE](LICENSE) is the MIT licence and covers only the parts named below as MIT.

## Game content

Pokémon Emerald's code, data, graphics, audio and text are © Nintendo, Creatures Inc. and
GAME FREAK inc. The decompiled form of that material in this tree (`src/` outside
`src/platform/`, `include/`, `asm/`, `data/`, `graphics/`, `sound/`, `constants/`) is not licensed
by this project. A built VPK contains it: do not distribute builds.

## Upstream decompilation

- **pret/pokeemerald** — <https://github.com/pret/pokeemerald>. The repository does not state a
  licence; this project does not relicense it.

## Code derived from other ports

| Component | Source | Licence | Used in |
|---|---|---|---|
| **pokeemerald-multiplatform** | <https://github.com/gradenGnostic/pokeemerald-multiplatform> | MIT ([LICENSE](LICENSE)) | The SDL2 platform layer this port starts from (`src/platform/sdl2.c`, `gba_fast_draw*.c`, `widescreen.c`, `bios.c`, `dma.c`, `cgb_audio.c`, `mods/`) and the original voxel renderer logic (map instances, metatile classification, atlas composition, follow camera) |
| **Emerald 3DS** | <https://github.com/ZallaxDev/emerald-3ds>, v0.5.0, commits `bcae4b7`, `8bba417` | **CC BY-NC-SA 4.0** (<https://creativecommons.org/licenses/by-nc-sa/4.0/>) | Logic and data ported to vitaGL and the Vita: the voxel overworld (`src/platform/voxel/`: buildings, relief, trees, signposts, lighting and shadows, weather, entities, 3D battle, 3D Fly cinematic `voxel_fly.c/.h`), the Emerald 3DS features (`src/platform/vita/`: `vita_stage.c`, `vita_daynight.c`, `vita_encounters.c`, `vita_extras.c`, `vita_nuzlocke.c`), the follower Pokémon (`src/follower_mon.c`), visible wild Pokémon (`src/wild_encounter.c`), the scene classification headers (`src/platform/vita/compat/`) and the voxel data in `assets/voxel/`, made with its generators and hand-made inputs (`3ds_port/scripts`, `3ds_port/assets/voxel`; the copy used to build them is kept outside this repository). The first, 3DS-style Vita interface (`vita_ui*.c`, `3ds_bottom_art.h` and related files) was also ported from it and was removed on 2026-11-13 |
| **Emerald 3DS** (languages) | <https://github.com/ZallaxDev/emerald-3ds>, `tools/locales/*.json.gz`, `tools/localize_*.py`, `tools/locale_lists.py`, `patches/pokeemerald/` (checkout of 2026-11) | **CC BY-NC-SA 4.0** | The Spanish, French and Italian ROM manifests under `tools/locales/` (its spans remapped onto this repository by `tools/locales/remap_manifest.py`), the staging steps of `tools/locales/localize.py` (text spans, ROM graphics, credits, Trainer Hill floors, Easy Chat ID lists) and the per-language staging patches under `tools/locales/` |
| **Brazilian Portuguese localization** | [WolffsRoom, PR #3](https://github.com/HctrRB/pokeemerald-vita-3ds/pull/3), commit `a218750c`, based on Emerald 3DS localization work | See the upstream notices above | Portuguese game catalogs, native UI translations, glyph composition, catalog staging and translation literal attribution |
| **Emerald 3DS** (web builder) | <https://github.com/ZallaxDev/emerald-3ds>, `builder/emerald3ds_builder/`, `tools/{gen_recipe,voxel_precompile,vtree_manifest,build_web_payload,release_audit}.py` (commit `bcae4b7`) | **CC BY-NC-SA 4.0** | Adapted to PS Vita (`EM3DPAK`, `VITAREL`, `UI2A`, `PKF1`, VPK packaging) in `builder/pokeemerald_vita_builder/` and `tools/vita_pak/{gba_symbols,vtree_manifest,gen_recipe,voxel_precompile,build_web_payload,release_audit}.py` |
| **Bravely Emerald** (reference) | <https://github.com/marcoscodas/bravely-emerald> | — | Visual design and shader/rendering reference for the PS Vita **HD-2D** mode: tilt-shift depth of field, quarter-res bright-pass and bloom, split-tone grading and vignette (`src/platform/voxel/voxel_hd2d_shader.c`, `Pass_DepthOfField` in `voxel_renderer.c`), street lamp / cave lantern point lights (`voxel_pointlights.c`), sun/moon light shafts, night fireflies, foliage wind sway, 16×16 Sobel tile relief (`voxel_grade.c`), soft contact shadows, HD-2D rain streaks/splashes, and the lower 25° camera tilt angle; the Pokecenter heal machine balls drawn on the machine in 3D (`voxel_entities.c`, `field_effect.c`) |
| **pokeemerald-rogue-vita** (reference) | <https://github.com/MinZe25/pokeemerald-rogue-vita> | — | Consulted as a reference for a few low-level techniques: resetting the game from a boot copy of its data, the link padding value, the DC-blocking audio filter and two renderer optimisations |

Emerald 3DS states (`LICENSE-PORT.md`, `NOTICE.md` of that repository) that its own port code is
CC BY-NC-SA 4.0 since v0.5.0, and that its voxel code in turn derives from
pokeemerald-multiplatform (MIT). Consequences for this repository:

- Files derived from Emerald 3DS are distributed under **CC BY-NC-SA 4.0**: attribution to
  "Zallax and Emerald 3DS contributors", **non-commercial use only**, and modified versions must
  be shared under the same licence.
- The MIT grant in [LICENSE](LICENSE) does **not** apply to those files.
- Each derived file should name its origin in its header comment. Until every header is
  updated, the list above is authoritative.

The resident visible wild PID/IV roll in src/pokemon.c and src/wild_encounter.c adapts Emerald
3DS patch 0093 from commit 541db41 (Zallax and Emerald 3DS contributors, CC BY-NC-SA 4.0).

The Vita startup RNG hook in src/main.c adapts Emerald 3DS patch 0079 from
commit 541db41 (Zallax and Emerald 3DS contributors, CC BY-NC-SA 4.0).

Visible wild pursuit in src/wild_encounter.c adapts Emerald 3DS patch 0102 from
commit 541db41 (Zallax and Emerald 3DS contributors, CC BY-NC-SA 4.0).

Balanced EXP in src/battle_script_commands.c adapts Emerald 3DS patch 0011 from
commit 541db41 (Zallax and Emerald 3DS contributors, CC BY-NC-SA 4.0).

## Original PS Vita code

Code written for this port that is not derived from Emerald 3DS (the VitaSDK/vitaGL backend,
build scripts, telemetry, the multicore pipeline) is offered under the MIT licence of
[LICENSE](LICENSE), like the multiplatform port it extends.

## Third-party libraries and tools

| Component | Licence | Use |
|---|---|---|
| VitaSDK toolchain, newlib, libraries | various open source | Build and runtime |
| vitaGL (Rinnegatamante) | LGPL-2.1 | OpenGL on SceGxm (linked) |
| SDL2 | zlib | Audio device, timing, threads |
| nlohmann/json (Niels Lohmann), in `tools/jsonproc/` | MIT | Host tool |
| pret host tools (`tools/preproc`, `gbagfx`, `aif2pcm`, `mid2agb`, `mapjson`, `jsonproc`, `scaninc`) | from pret | Asset conversion at build time |

## Follower Pokémon assets

The overworld sprites and messages in `assets/followers/` come from pret/pokeheartgold (commit
`3291d88a7e3e264b503024ead80f4d8b55b835cd`) and Poké Corpus by abcboy101 (commit
`5d1da078d70dea5c9feaaba7575626eab4f10a08`), through the forks listed in
`assets/followers/sources.txt`. They are Nintendo, Creatures and GAME FREAK's work and are not
relicensed.

The Eon Ticket post-League event in data/scripts/players_house.inc adapts
Emerald 3DS v0.6.0 patch 0100 by luksgrin and Emerald 3DS contributors
(CC BY-NC-SA 4.0).

The Mystic Ticket post-League event in data/maps/Route119_WeatherInstitute_2F/scripts.inc
adapts Emerald 3DS v0.6.0 patch 0101 by luksgrin and Emerald 3DS contributors
(CC BY-NC-SA 4.0).

The additional TIMED wild encounter slots in src/platform/vita/vita_encounters.c
adapt Emerald 3DS v0.6.0 (Zallax and Emerald 3DS contributors, CC BY-NC-SA 4.0).

Jirachi and Aurora Ticket scripts, layouts, tile changes and logic adapted from Emerald 3DS v0.6.0 (95b49135), patch 0097, by @luksgrin, ZallaxDev and contributors, CC BY-NC-SA 4.0. Vita adaptations preserve existing IDs and native runtime interfaces.

Celebi shrine scripts, layouts, tile changes and logic adapted from Emerald 3DS v0.6.0 (95b49135), patch 0098, by @luksgrin, ZallaxDev and contributors, CC BY-NC-SA 4.0. Vita adaptations preserve existing IDs and native runtime interfaces.

Old Sea Map scripts, layouts, tile changes and logic adapted from Emerald 3DS v0.6.0 (95b49135), patch 0099, by @luksgrin, ZallaxDev and contributors, CC BY-NC-SA 4.0. Vita adaptations preserve existing IDs and native runtime interfaces.

Fly sky scene adapted from Emerald 3DS v0.6.0 (95b49135), 3ds_fly_sky.c and video/overlays.inc by ZallaxDev and contributors, CC BY-NC-SA 4.0. Vita uses its pinned frame and cloud compositor.

Opponent fainting poses adapted from Emerald 3DS v0.6.0 (95b49135), 3ds_battle_taunt.c and patch 0106 by @darkmattericecoffee, ZallaxDev and contributors, CC BY-NC-SA 4.0. Vita uses a bounded game task.

Directional water highlights adapted from Emerald 3DS v0.6.0 (95b49135), DrawGlitter by ZallaxDev and contributors, CC BY-NC-SA 4.0. Vita reuses its surface particle batch.

Idle wingbeats adapted from Emerald 3DS v0.6.0 (95b49135), patch 0056 by ZallaxDev and contributors, CC BY-NC-SA 4.0. Vita keeps its own visible sprite slot management.

Cave atmosphere adapted from Emerald 3DS v0.6.0 (95b49135) by ZallaxDev and contributors, CC BY-NC-SA 4.0, using the Vita fog and mote batches.

The idle action menu animations in `src/battle_controller_player.c` adapt `3ds_port/src/3ds_battle_taunt.c` from [Emerald 3DS v0.6.0](https://github.com/ZallaxDev/emerald-3ds/tree/v0.6.0), by ZallaxDev, darkmattericecoffee and contributors, under CC BY-NC-SA 4.0. Vita uses the game frame counter, checks task capacity and keeps its native controls.

The STEP profile and side clipping in voxel_mesh_builder.c adapt Emerald 3DS v0.6.0 voxel_mesh_builder.c, by ZallaxDev and contributors (CC BY-NC-SA 4.0). Vita uses tile coordinates before depth stretch and an immutable lookup.

The selection of airborne encounters in voxel_fly_game.c adapts 3ds_port/src/3ds_fly_sky.c from Emerald 3DS v0.6.0 by darkmattericecoffee and contributors (CC BY-NC-SA 4.0). The Vita port captures two small visitors and reuses the cinematic texture.
