---
title: Test stairs with the real depth grid because a one-tile fall cancels a row
author: Hrast
date: 2026-12-15
branch: codex/emerald-3ds-integration
id: l-e8268111
scope: repo
status: active
src: agent
touches:
  - docs/reference/VOXEL_ENGINE.md
  - src/platform/voxel/voxel_mesh_builder.c
---

## Decided
Test stair emission against the actual elevation and displacement grids together. Preserve both ends in Vita coordinates and invert the local profile shear for the side intersections too.
## Tried and ruled out
A flat displacement fixture passed every mixed mask, but on every authored staircase the displacement dropped by exactly one tile across one row. The original positive-depth check silently rejected all 375 faces.
## Watch out
A successful mask lookup or a compiling renderer cannot establish that geometry was emitted. Exercise the emitter and check for non-degenerate runs.
In the code: VoxelRelief_Cell, VoxelRelief_Depth and EmitSteps in src/platform/voxel.
