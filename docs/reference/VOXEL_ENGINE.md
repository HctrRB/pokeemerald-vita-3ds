# Voxel engine

Type: reference · Audience: developers · Status: current
Verified against: `72713b86`

The 3D overworld ("diorama") is drawn from the live GBA map state: the game still runs its
2D field logic, and `src/platform/voxel/` turns the current map and its neighbours into 3D
geometry every frame. The logic comes from pokeemerald-multiplatform's voxel renderer and
Emerald 3DS (see [NOTICE.md](../../NOTICE.md)); the GPU code is written for vitaGL.

## Modules

| File | Role |
|---|---|
| `voxel_world.c/h` | Logical map view: map instances (current map + connected maps) with their offsets, layout swaps, tile/metatile queries. Its game-side questions (is the field shown, location, layout swaps, weather, fade) are asked on Core 1 in `VoxelWorld_CaptureField` and read by Core 0 from the game frame (`VoxelWorld_IsMapAvailable`…) |
| `voxel_camera.c/h` | Follow camera, pure state and math (no GL). Shift on map changes |
| `voxel_atlas.c/h` | Metatile atlas: composes GBA tiles into texture pages; tracks animated metatiles per page |
| `voxel_mesh_builder.c/h` | CPU geometry for one chunk: ground rows, cliffs, seam skirts, water |
| `voxel_relief.c/h` | Terrain relief read from `relief.bin`: cliffs, stairs, sea rocks |
| `voxel_regions.c/h` | Precomputed role of each cell (4 bits per cell), from `regions.bin` |
| `voxel_building.c/h` | Buildings modelled from their own drawing (`buildings.bin`), with a texture page LRU |
| `voxel_tree.c/h` | General-tileset trees, tall grass, ash grass & flowers (`trees.rgba5551`) |
| `voxel_sign.c/h` | Signposts and street lamps with pixel-masked geometry (`signposts.bin`) |
| `voxel_lighting.c/h` | Sun from the in-game clock, baked into vertex colours; cast shadows; face shading |
| `voxel_grade.c/h` | Colour grade (GBA / HD-2D) and CPU-baked tile relief |
| `voxel_hd2d_shader.c/h` | HD-2D 30 FPS post-processing shaders (box downsample, bright-pass, Kawase bloom, DoF composite) |
| `voxel_lamps.c/h` | Night lights per chunk: the street lamps found among the signs plus fixed lights (Lilycove's beacon) |
| `voxel_pointlights.c/h` | Point lights on characters: night lamps (steady) and the cave lantern (flickering) |
| `voxel_entities.c/h` | Player, NPC, follower and field-effect billboards from the game frame's entities (captured on Core 1 by `VoxelEntities_Capture`); cast shadows, doors |
| `voxel_fly.c/h`, `voxel_fly_game.c/h` | The 3D Fly cinematic: the state machine, and its Core 1 owner with the `VoxelFlySnapshot` Core 0 draws from |
| `voxel_sprite_slots.c/h` | Slots of the sprite atlas used by the billboards |
| `voxel_battle.c/h` | The 3D battle stage built from the map the battle started on |
| `voxel_swoop.c/h` | The transition between the voxel field and 2D screens |
| `voxel_arena.c/h` | Fixed memory blocks claimed once (no fragmentation) |
| `3ds_field_view.c/h` | The part of the overworld shown, in metatiles, for map objects |
| `voxel_tuning.h` | Tuning values: chunk area, build budgets, pacing, atmosphere, DoF |
| `voxel_renderer.c/h` | Everything GPU-side: chunk cache, I/O worker, atlas upload, passes, weather, DoF, overlay. See [RENDERING.md](RENDERING.md) |
| `3ds_*.h`, `port_*.h`, `voxel_file.h`, `voxel_unswizzle.h` | Compatibility shims kept from the 3DS code (logging, platform, file access, Morton unswizzle for 3DS-format pages) |

`VoxelRelief_Init` checks the VXL4 layout and height records, cut variant references and optional edge table before installing the decoded relief. A failed load preserves the installed blob, shadow surface data and lookup state. Reload at renderer initialization while chunk workers are idle.

`VoxelBuildings_Init` stages VXB8 and VXB9 tables, verifies texture extents (including glass) and validates ANIM references before installation. It keeps separate page streams for the renderer and I/O worker. Treat an installed pack as immutable and load a replacement only during quiescent renderer initialization. A failed replacement preserves the previous tables and streams.

## Chunks

- The world is split into chunks of `CHUNK_SIZE`×`CHUNK_SIZE` metatiles. Up to `MAX_CHUNKS`
  chunk slots are cached, each with its own GL vertex buffer; the geometry lives only there.
- A build has three phases: `PrepareChunkJob` (Core 0: the chunk's window and the atlas slot of
  every map it touches), `ComputeChunkJob` (geometry and lighting into `sChunkStaging`, no GL)
  and `CommitChunkJob` (Core 0: building pages, slot, VBO upload, recording the exact
  `(sAsyncAtlasGen, sAsyncAtlasExt)` the worker computed against so uncovered chunks rebuild
  immediately after an atlas extension).
- Per frame: frustum-cull candidate chunks (widened by how far each chunk's buildings reach)
  and draw the built ones. Visible holes are built on
  Core 0; every other build (chunks about to enter the view, dated chunks, pre-warming ahead of
  the movement) goes to `VoxelChunkWorker` on Core 2, in batches. See
  [RENDERING.md](RENDERING.md) for the policy and [THREADS.md](THREADS.md) for the worker.
- A chunk is rebuilt when its content hash changes (scripts changing tiles, doors, the sun
  moving). The hash is compared once per world epoch (`sWorldEpoch`, bumped on those changes), so
  chunks off screen at the time are checked when they come back into view.
- Chunks used in the current or previous frame are never evicted.
- Lighting is most of a build (rays and contact AO); a chunk costs ~6 ms on average and up to
  ~35 ms on mountains (logs/sesion 27).

## Atlas

- Metatile pages are composed by `VoxelAtlas_JobStep` into `VOXEL_ATLAS_SLOTS` LRU slots,
  so neighbouring maps with other tilesets keep their textures. A slot used by a chunk on screen
  is marked used every frame, so the LRU never recomposes it for another tileset while visible.
- When the current map changes during play (a crossing), its slot is extended over several frames
  (`AtlasExtend_*`, `VOXEL_ATLAS_EXTEND_BUDGET_MS` a frame) via scratch staging so the slot keeps
  serving cleanly meanwhile, since an extension keeps every metatile where it was, and its tile
  animation waits until the end. Warps extend at once. Compose or GL upload failures are counted
  under `VITA_PERF_C_ATLAS_FAILURES` and leave the slot intact for retry.
- Animated tiles (water, flowers, shores) are re-read from BG VRAM and the dirty rows of
  the active slot and visible same-primary neighbours are written directly (`WriteAtlasRowsDirect`)
  on the same frame so animations stay synchronised across map borders (`sSlotPendingPrimary`
  catches up neighbours returning into view). Secondary tiles of other slots are not refreshed
  from VRAM (VRAM holds only the current map's secondary tileset).

## Map changes

Crossing into a connected map: Core 1 calls `GameFrame_BeginMapMutation` (sets `sMapMutationLock`
and starts a new map epoch) and rebuilds the layout. Core 0 keeps drawing the previous instances and
game frame until `GameFrame_MapSettled()` (no change under way, and the pinned frame is of the new
map), then `VoxelCamera_Shift` re-bases the camera
and `VoxelWorld_GetInstanceOffset` aligns entities that are still in the old map's
coordinates. Cached chunks are not rebuilt nor re-uploaded: `ShiftChunkCoordinates` moves their
grid position and their `drawOffsetX/Z`, a translation applied when they are drawn. Chunk
geometry lives only in the VBOs; a single staging buffer (`sChunkStaging`) holds the chunk being
built. The world-anchored atmosphere (fog and sand banks, motes, weather particles, world rays,
Fly cloud wisps) wraps its pattern on map coordinates plus `sAtmoAnchorX/Z`, which the crossing
moves by the opposite of the shift, so the pattern stays put across the border; live surface FX
are moved with the chunks (`SurfaceFx_ShiftCoordinates`). A warp starts them afresh behind its fade.
NPCs of connected maps are spawned ahead of the border
(`event_object_movement.c`, `TrySpawnObjectEvents`). See [THREADS.md](THREADS.md).

## Data files

All under `assets/voxel/`, packed into the VPK as `app0:voxel/`. Their generators are not in
this repository; see [ASSETS.md](ASSETS.md).

## Tuning values

Everything that changes how the 3D world looks or how its work is paced is in
[`src/platform/voxel/voxel_tuning.h`](../../src/platform/voxel/voxel_tuning.h): the chunk area around
the camera, build budgets and pre-warming, the chunk worker switch, atlas and texture pacing,
colour grade and haze, fog, weather, motes and the depth-of-field bands. Capacities that size
buffers (chunk vertex caps, slot counts, FBO sizes) stay next to their structures in
`voxel_renderer.c`, and structured data (weather kinds, fog banks, light tables) stays with the
code that reads it.

### VXB9 bridge spans

Emerald 3DS v0.6.0 adds model spans after the placement conditions. A switch may sit immediately below its model (Elite Four doors). VoxelBuildings_Init validates the model index and distinct endpoints before reading vertices. VoxelBuildings_EmitSome interpolates the two ground samples on dynamic bridge vertices only. Vita applies its existing depth stretch once and leaves ground patches unchanged.

### Extended VXL4 imports

VoxelRelief_Init accepts ordered optional EDGE, UNDR, OPEN, UPRT and STEP tables from Emerald 3DS v0.6.0. Unknown, repeated, truncated and out-of-order tables fail before publication. VoxelWorld_Underground uses OPEN with the pinned GameFrame layout so the summit of Navel Rock receives outdoor light and fog. Gameplay type and chunk selection stay unchanged. VoxelRelief_Under reads the aligned UNDR grid for thin decks. VoxelRelief_ForEachCut includes the lower materials in both atlas selection paths. EmitUnderDeck draws the lower terrain and joins neighbouring walls to its depth. ObjectDeck gives a building deck priority and otherwise samples VoxelRelief_DeckOffset for actors on multi-level grid cells with an authored lower surface. Camera and player use the same height correction. Upright doors and stair risers still require separate renderer support.

VoxelBuildings_Init and the renderer share VOXEL_MAX_BUILDING_PAGES. The page index covers the v0.6.0 pack independently of VOXEL_BUILDING_CACHE_SLOTS. TakePage checks the padded area against the worker scratch capacity before publication. No additional GPU pages are kept resident.

### Vita vegetation

VoxelTree_Part resolves secondary tileset IDs before the grass fallback. EmitSmallCell selects the ash and Ever Grande trunks, and ShrubColumn switches the Fortree secret base between closed and open crowns with a shared floor. Ordinary tall grass, ash grass and flowers remain in the native animated pass. Keep the existing mutually exclusive dispatch in VoxelTree_EmitInstance.

Large trees use Emerald 3DS v0.6.0 artwork and terrain rules. SecondaryLarge samples the trunk row for the crown while retaining the cell's own floor. HugeSlice clips half-cell edges on Birth Island. EmitHugeCell uses Vita's split cards and CellOccludes handles their separate shadow shape. No extra traversal or render pass is added.

VoxelWorld_UsesTreeSprites also recognizes Faraway Island and the Birth Island exterior when the game marks them indoor. This exception is local to vegetation. FortreeWood keeps the same trunk under both bridge positions. The VXB9 placement switch selects the visible plank.

VoxelRelief_Steps searches sorted STEP records in the validated relief blob. VoxelMesh_EmitGroundRow uses EmitSteps for eligible descending faces, preserving both lattice edges before depth stretch. Actor movement follows the mean slope. Special art and unsupported profiles retain the regular relief path.

When a STEP face has zero depth after relief displacement, EmitSteps computes its profile in a locally sheared plane and maps the corners and side intersections back to Vita coordinates. This gives horizontal treads and recessed risers while the outer edges still meet the original face. The camera, contact heights and adjacent meshes use the same coordinates as before.
