---
title: Keep Vita grass animation separate from island tree artwork
author: Hrast
date: 2026-12-15
branch: codex/emerald-3ds-integration
id: l-5bce631b
scope: repo
status: active
src: agent
touches:
  - docs/reference/VOXEL_ENGINE.md
  - src/platform/voxel/voxel_tree.c
  - src/platform/voxel/voxel_world.c
  - tools/fixtures/test_tree_sway.py
---

## Decided
Reserve the last two tiles on the bottom row for Vita flowers and ash. Keep native player-responsive grass and use a single vegetation dispatch per cell.
## Tried and ruled out
The original animation slots overlap the Birth Island tree floor in the expanded artwork. Reusing the 3DS tuft pass would duplicate the standing grass.
## Watch out
CPU opacity, GL row inversion and sway tagging must agree. Keep the two Fortree bridge states on identical foliage.
In the code: VOXEL_FLOWER_X, VOXEL_ASH_X, VOXEL_SWAY_Y, TagAndPartitionTreeSway and tools/fixtures/test_tree_sway.py.
