---
title: Regenerate map events and invalidate assembly dependencies when adding rooms
author: Hrast
date: 2026-12-15
branch: codex/emerald-3ds-integration
id: l-f2d2439a
scope: repo
status: active
src: agent
touches:
  - CMakeLists.txt
  - NOTICE.md
  - data/event_scripts.s
  - data/layouts/layouts.json
  - data/maps/MeteorFalls_B1F_2R/map.json
  - data/maps/MeteorFalls_B1F_2R/scripts.inc
  - data/maps/MeteorFalls_StevensCave/map.json
  - data/maps/MeteorFalls_StevensCave/scripts.inc
  - data/maps/MossdeepCity_SpaceCenter_1F/scripts.inc
  - data/maps/map_groups.json
---

## Decided
Regenerate layout and map inputs before staging a new dungeon. Track the generated event includes and map constants as dependencies of the corresponding assembly objects in localized builds.

## Tried and ruled out
Remapping the text manifest alone left an unresolved local object ID. Regenerating maps fixed that relocation, but a stale event object still survived an incremental build and left the new room's event symbol undefined at link time.

## Watch out
A successful map JSON check does not exercise the script relocations. Verify the event symbol in the linked image after the incremental build.

In the code: run make -f vita/assets.mk before build_vita.ps1. Check data/map_events.s and the VITA_MAP_EVENT_INCLUDES dependencies in CMakeLists.txt. A remaining R_ARM_ABS16 for a LOCALID can indicate stale map_event_ids.h.
