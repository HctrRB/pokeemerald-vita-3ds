# Runtime files

Type: reference · Audience: players and developers · Status: current
Verified against: `72713b86`

What the game reads from the VPK and reads or writes on the memory card.

## In the VPK (`app0:`)

| Path | Read by | Content |
|---|---|---|
| `eboot.bin` | System loader | Executable (ELF + Core 0/1/2 runtime; externalized sections reserved as NOLOAD) |
| `emeraldvita.pak` | `src/platform/vita/vita_data.c` (`VitaPakFormat_OpenPath`) | `VITA_PAK_MAGIC` data pack (`gamedata/gamedata.bin`, `scripts/scripts.bin`, `sound/songs.bin`, `maps/layouts.bin`, `data/**`, `graphics/**`) |
| `engine/abi.bin` | `src/platform/vita/vita_data.c` | 32-bit FNV-1a ABI digest checked against `emeraldvita.pak` at boot |
| `assets/asset_index.bin` | `src/platform/vita/vita_assets.c` | Externalized `INCBIN` stub index and multi-part path table |
| `gamedata/gamedata.rel`, `scripts/scripts.rel`, `sound/songs.rel` | `src/platform/vita/vita_data.c` (`VitaData_LoadBundle`) | ASLR relocation tables for the three loaded bundles |
| `voxel/` | `src/platform/voxel/` | Voxel world data ([ASSETS.md](ASSETS.md)) |
| `ui/` | `src/platform/vita/vita_stage.c` | Intro leaves margins |
| `ui2/` | `src/platform/ui/ui_assets.c` | The new UI's fixed atlas (and `ui2/locale.bin` on non-English builds) |
| `followers/followers.pak` | `src/follower_mon.c` (`vita_pak.c`) | Follower sprites and messages (PKF1 container) |

The runtime validates the physical file size, index bounds and every entry's stored extent before
mounting an EM3DPAK. Compressed entries and mismatched stored/raw sizes fail at mount. The index
retains its ID order and CRC checks. Partial reads through `VitaData_ReadRange` check the requested
range without rereading the entire entry. Full reads through `VitaPakFormat_ReadPayload` still verify the
payload CRC.

## On the memory card (`ux0:data/POKEVITA/`)

| File | Written by | When | Content |
|---|---|---|---|
| `saves/pokeemerald*.sav` | `sdl2.c` | Always | Saves, 128 KB GBA flash layout; slot 1–3 (`VitaControls_GetSavePath`) |
| `pokeemerald.cfg` | `sdl2.c` `StoreConfigFile` | Always | Platform settings (filter, buttons, 3D on/off, framerate…) |
| `settings.txt` | `src/platform/vita/vita_extras.c` | Always | Extras, graphics and voxel options (`VitaExtras_GetFast`) |
| `emeraldvita.pak` | — (read by `vita_data.c`) | Read only | Checked right after `app0:emeraldvita.pak` when testing/installing a pack externally |
| `followers/followers.pak` | — (read by `vita_pak.c`) | Read only | Looked for after `app0:`, so a pack can be installed without rebuilding the VPK |
| `thread_violations.log` | `src/platform/vita/vita_game_thread.c` | Only on a violation | Game state changed off the game thread, with the caller's address ([../guides/DEBUGGING.md](../guides/DEBUGGING.md)) |
| `debug.log` | `VITA_LOG` | Builds with `VITA_LOGGING` | Boot and error log |
| `perf_summary.txt`, `perf_frames.csv` | `src/platform/vita/vita_perf.c` | Builds with `VITA_TELEMETRY` | Per-frame telemetry |
| `ui_stall.log` | `src/platform/ui/ui_stall.c` | Builds with `VITA_TELEMETRY` | New UI stalls over 100 ms, and which core held the frame |

A save operation writes the emulated flash image once, after its sector work succeeds.
TrySavingData owns full saves, the repair screen writes after the final successful repair,
and the erase screen and TryWriteSpecialSaveSector each own their separate write.
Platform_StoreSaveFile reports filesystem errors to these callers. A host error from a full
save leaves sector repair inactive and suppresses the successful-save update to Nuzlocke.

Core 1 resolves the selected save slot before loading the game state. A legacy short file keeps its
existing bytes and gets erased-flash padding. A missing primary can recover the slot's own backup
when it contains a complete checksummed save. A host read failure disables writes until the slot
can be reopened. A staged temporary file has no authority at boot.

The writer verifies the temporary image's write, flush and close, rotates the old primary to the
backup, publishes the replacement and reopens the current descriptor. Intentional erase retires
the old backup before removing the primary. Vita testing is required for survival across a
power loss and for the filesystem's directory update ordering.

A crash leaves `ux0:data/psp2core-*.psp2dmp`, written by the system
([../guides/DEBUGGING.md](../guides/DEBUGGING.md), "Crash dumps").

Party EXP Share accepts OFF, legacy ON and BALANCED through Platform_NormalizeExpShare.
The explicit expShare key in pokeemerald.cfg takes precedence at boot and is synchronized to
settings.txt. When that key is absent, the extras selection supplies the startup value.

### Post-League ferry events

The Eon Ticket letter checks the televised roaming species through
CheckSpeciesInParty. Mom preserves an existing ferry unlock and recognizes
a ticket already in the Bag or PC. For a new award, the script sets
FLAG_ENABLE_SHIP_SOUTHERN_ISLAND and FLAG_EON_TICKET_GIVEN only after
giveitem succeeds. The existing harbor and Southern Island scripts own
the ferry and encounter. Existing map and special IDs keep their order.

The Weather Institute unlocks the Mystic Ticket only after the League and
after both abnormal-weather encounters are resolved. It recognizes an existing
ticket in the Bag or PC and keeps an unlocked ferry intact. Otherwise,
CheckSpeciesInParty requires Groudon, Kyogre and Rayquaza. A full Bag leaves
FLAG_ENABLE_SHIP_NAVEL_ROCK and FLAG_MYSTIC_TICKET_GIVEN unset for a retry.

### Jirachi and Aurora Ticket

Meteor Falls uses the existing Vita timed encounter option and night phase for Lunatone in the field and the navigator. Enable timed encounters to obtain it locally. CheckJirachiCosmicAlignment tests both party endpoints and Cosmic Power. An owned Aurora Ticket unlocks the ferry without a duplicate. The delivery flag follows successful acquisition.

### Celebi shrine

ShouldBloomCelebiMeadow runs on the failed Sweet Scent path after the League. The shrine accepts a captured Jirachi or a party member that is not an egg. The hidden passage and chamber append dungeon IDs.

### Old Sea Map

The Abandoned Ship adds a flooded hold and two engine room levels. The map and Escape Rope use separate persistent item flags. DoLavaridgeGym1FWarp is appended to the script specials table.

### Event data in builder recipes

find_vtree_symbols limits ROM lookups to the original tables. EVENT_ROOMS follow both tables in the same order. The recipe carries authored geometry metadata for these rooms and the added entrance warps and shrine signs. build_tree combines them with the original ROM-backed maps. Missing original symbols still fail generation. Rebuild the desktop builder alongside recipes using this extension.

For private host verification, gen_recipe.py --local-event-inputs records only SHA-256 values for the allowlisted F6 files. build_tree requires the matching event_root and checks those hashes. The ordinary ROM-only generator still rejects non-ROM voxel literals. This local recipe cannot be used for a public web build.
